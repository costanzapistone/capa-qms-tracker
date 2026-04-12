"""
capa_manager.py
===============
Business logic layer for CAPA CRUD operations.

All database interactions for CAPA records go through this module.
The UI layer (Streamlit pages) should NEVER query the database directly —
it always calls these functions instead.

This separation ensures:
  - Testability  : logic can be unit-tested without a running UI
  - Traceability : every state change goes through a single controlled path
  - Compliance   : audit logging is enforced at the business layer

Standards alignment:
  - ISO 13485:2016  §8.5.2   Corrective action procedure
  - ISO 13485:2016  §8.5.3   Preventive action procedure
  - ISO 13485:2016  §4.2.4   Control of records
  - FDA 21 CFR §820.100      CAPA requirements
"""

from datetime import datetime, date
from typing import Optional

from sqlalchemy.orm import Session

from app.database import CAPA, AuditLog, get_engine, get_session, init_db
from app.risk_calculator import calculate_rpn, get_risk_level

# ── Valid workflow states (ISO 13485 §8.5.2 closed-loop process) ──────────────
VALID_STATUSES = [
    "Open",
    "In Progress",
    "Pending Verification",
    "Closed",
]

# ── Valid CAPA sources ────────────────────────────────────────────────────────
VALID_SOURCES = [
    "Internal Audit",
    "Customer Complaint",
    "Supplier Issue",
    "Regulatory Inspection",
    "Internal Finding",
    "Post-Market Surveillance",
    "Management Review",
]

# ── Valid product/process areas ───────────────────────────────────────────────
VALID_PRODUCT_AREAS = [
    "Software",
    "Hardware",
    "Manufacturing Process",
    "Documentation",
    "Supplier / Supply Chain",
    "Labelling",
    "Clinical / Post-Market",
]


# ── Helper: generate a unique CAPA number ─────────────────────────────────────
def _generate_capa_number(session: Session) -> str:
    """
    Generate the next sequential CAPA number in format CAPA-YYYY-NNN.

    Example: CAPA-2024-001, CAPA-2024-002, ...
    Resets numbering each year.
    """
    year = datetime.utcnow().year
    prefix = f"CAPA-{year}-"

    # Count existing CAPAs for this year
    count = (
        session.query(CAPA)
        .filter(CAPA.capa_number.like(f"{prefix}%"))
        .count()
    )
    return f"{prefix}{count + 1:03d}"


# ── CREATE ────────────────────────────────────────────────────────────────────
def create_capa(
    title: str,
    description: str,
    source: str,
    product_area: str,
    severity: int,
    occurrence: int,
    detection: int,
    assigned_to: str,
    due_date: str,
    created_by: str,
    session: Optional[Session] = None,
) -> CAPA:
    """
    Create a new CAPA record and persist it to the database.

    Args:
        title         : Short description of the nonconformance
        description   : Full description of the problem
        source        : Where it was identified (e.g. 'Internal Audit')
        product_area  : Affected area (e.g. 'Software')
        severity      : Risk severity score 1–10
        occurrence    : Risk occurrence score 1–10
        detection     : Risk detection score 1–10  (higher = harder to detect)
        assigned_to   : Name of the responsible person
        due_date      : Target closure date (YYYY-MM-DD string)
        created_by    : Username of the initiator
        session       : Optional SQLAlchemy session (created if not provided)

    Returns:
        The newly created CAPA object.

    Raises:
        ValueError: If any required field is invalid.
    """
    # ── Input validation ──────────────────────────────────────────────────────
    if not title or not title.strip():
        raise ValueError("CAPA title cannot be empty.")
    if source not in VALID_SOURCES:
        raise ValueError(f"Invalid source. Must be one of: {VALID_SOURCES}")
    if product_area not in VALID_PRODUCT_AREAS:
        raise ValueError(f"Invalid product area: {product_area}")
    for name, val in [("severity", severity), ("occurrence", occurrence),
                      ("detection", detection)]:
        if not (1 <= val <= 10):
            raise ValueError(f"{name} must be between 1 and 10 (got {val}).")

    close_session = session is None
    if session is None:
        session = get_session()

    try:
        rpn = calculate_rpn(severity, occurrence, detection)
        risk_level = get_risk_level(rpn)
        capa_number = _generate_capa_number(session)

        new_capa = CAPA(
            capa_number=capa_number,
            title=title.strip(),
            description=description.strip(),
            source=source,
            product_area=product_area,
            severity=severity,
            occurrence=occurrence,
            detection=detection,
            rpn=rpn,
            risk_level=risk_level,
            assigned_to=assigned_to.strip(),
            due_date=due_date,
            status="Open",
            created_by=created_by,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        session.add(new_capa)
        session.flush()  # assigns the ID before creating audit log

        # Audit log entry for creation
        _log_change(
            session=session,
            capa_id=new_capa.id,
            changed_by=created_by,
            field_changed="status",
            old_value=None,
            new_value="Open",
        )

        session.commit()
        session.refresh(new_capa)
        return new_capa

    except Exception:
        session.rollback()
        raise
    finally:
        if close_session:
            session.close()


# ── READ ──────────────────────────────────────────────────────────────────────
def get_all_capas(session: Optional[Session] = None) -> list[CAPA]:
    """Return all CAPA records ordered by creation date (newest first)."""
    close_session = session is None
    if session is None:
        session = get_session()
    try:
        return session.query(CAPA).order_by(CAPA.created_at.desc()).all()
    finally:
        if close_session:
            session.close()


def get_capa_by_id(capa_id: int, session: Optional[Session] = None) -> Optional[CAPA]:
    """Return a single CAPA by its integer ID, or None if not found."""
    close_session = session is None
    if session is None:
        session = get_session()
    try:
        return session.query(CAPA).filter(CAPA.id == capa_id).first()
    finally:
        if close_session:
            session.close()


def get_capas_by_status(status: str, session: Optional[Session] = None) -> list[CAPA]:
    """Return all CAPAs with a given status."""
    close_session = session is None
    if session is None:
        session = get_session()
    try:
        return session.query(CAPA).filter(CAPA.status == status).all()
    finally:
        if close_session:
            session.close()


def get_overdue_capas(session: Optional[Session] = None) -> list[CAPA]:
    """Return all open CAPAs whose due_date has passed today."""
    close_session = session is None
    if session is None:
        session = get_session()
    try:
        today = date.today().isoformat()
        return (
            session.query(CAPA)
            .filter(CAPA.status != "Closed")
            .filter(CAPA.due_date < today)
            .all()
        )
    finally:
        if close_session:
            session.close()


# ── UPDATE ────────────────────────────────────────────────────────────────────
def update_capa_field(
    capa_id: int,
    field: str,
    new_value,
    changed_by: str,
    session: Optional[Session] = None,
) -> CAPA:
    """
    Update a single field on a CAPA and auto-create an audit log entry.

    Args:
        capa_id    : ID of the CAPA to update
        field      : Name of the field to change (e.g. 'status', 'assigned_to')
        new_value  : The new value for the field
        changed_by : Username making the change
        session    : Optional session

    Returns:
        The updated CAPA object.

    Raises:
        ValueError : If the CAPA is not found or the field is not allowed.
    """
    EDITABLE_FIELDS = {
        "title", "description", "source", "product_area",
        "severity", "occurrence", "detection",
        "assigned_to", "due_date", "status",
        "root_cause", "corrective_action", "preventive_action",
        "effectiveness_check",
    }

    if field not in EDITABLE_FIELDS:
        raise ValueError(f"Field '{field}' cannot be updated via this function.")

    close_session = session is None
    if session is None:
        session = get_session()

    try:
        capa = session.query(CAPA).filter(CAPA.id == capa_id).first()
        if capa is None:
            raise ValueError(f"CAPA with id={capa_id} not found.")

        old_value = str(getattr(capa, field))

        # If updating RPN components, recalculate RPN and risk level
        rpn_fields = {"severity", "occurrence", "detection"}
        if field in rpn_fields:
            setattr(capa, field, new_value)
            new_rpn = calculate_rpn(capa.severity, capa.occurrence, capa.detection)
            capa.rpn = new_rpn
            capa.risk_level = get_risk_level(new_rpn)
        else:
            setattr(capa, field, new_value)

        capa.updated_at = datetime.utcnow()

        # If closing the CAPA, record the closure timestamp
        if field == "status" and new_value == "Closed":
            capa.closed_at = datetime.utcnow()

        _log_change(
            session=session,
            capa_id=capa_id,
            changed_by=changed_by,
            field_changed=field,
            old_value=old_value,
            new_value=str(new_value),
        )

        session.commit()
        session.refresh(capa)
        return capa

    except Exception:
        session.rollback()
        raise
    finally:
        if close_session:
            session.close()


def advance_status(
    capa_id: int,
    changed_by: str,
    session: Optional[Session] = None,
) -> CAPA:
    """
    Advance the CAPA to the next status in the workflow.

    Transition map (ISO 13485 closed-loop):
        Open → In Progress → Pending Verification → Closed

    Raises:
        ValueError: If the CAPA is already Closed.
    """
    capa = get_capa_by_id(capa_id, session)
    if capa is None:
        raise ValueError(f"CAPA id={capa_id} not found.")

    current_idx = VALID_STATUSES.index(capa.status)
    if current_idx == len(VALID_STATUSES) - 1:
        raise ValueError("This CAPA is already Closed.")

    next_status = VALID_STATUSES[current_idx + 1]
    return update_capa_field(capa_id, "status", next_status, changed_by, session)


# ──  AUDIT LOG ────────────────────────────────────────────────────────────────
def _log_change(
    session: Session,
    capa_id: int,
    changed_by: str,
    field_changed: str,
    old_value,
    new_value,
) -> None:
    """Internal helper: write a row to the audit_log table."""
    log_entry = AuditLog(
        capa_id=capa_id,
        changed_by=changed_by,
        field_changed=field_changed,
        old_value=str(old_value) if old_value is not None else None,
        new_value=str(new_value) if new_value is not None else None,
        timestamp=datetime.utcnow(),
    )
    session.add(log_entry)


def get_audit_log(capa_id: int, session: Optional[Session] = None) -> list[AuditLog]:
    """Return the full audit trail for a given CAPA, oldest first."""
    close_session = session is None
    if session is None:
        session = get_session()
    try:
        return (
            session.query(AuditLog)
            .filter(AuditLog.capa_id == capa_id)
            .order_by(AuditLog.timestamp.asc())
            .all()
        )
    finally:
        if close_session:
            session.close()


# ── DELETE (restricted — only for admin use) ──────────────────────────────────
def delete_capa(capa_id: int, deleted_by: str,
                session: Optional[Session] = None) -> bool:
    """
    Permanently delete a CAPA record.

    ⚠️  In a real regulated environment, CAPAs are NEVER deleted —
    they are closed or voided instead. This function exists only for
    admin/test purposes.
    """
    close_session = session is None
    if session is None:
        session = get_session()
    try:
        capa = session.query(CAPA).filter(CAPA.id == capa_id).first()
        if capa is None:
            return False
        session.delete(capa)
        session.commit()
        return True
    except Exception:
        session.rollback()
        raise
    finally:
        if close_session:
            session.close()


# ── Quick smoke test ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    engine = init_db()
    print("Creating a test CAPA...")
    capa = create_capa(
        title="Software crash during navigation procedure",
        description="System froze during intraoperative image registration step.",
        source="Internal Finding",
        product_area="Software",
        severity=8,
        occurrence=3,
        detection=4,
        assigned_to="Costanza Pistone",
        due_date="2024-06-30",
        created_by="admin",
    )
    print(f"✅ Created: {capa}")
    print(f"   RPN={capa.rpn}, Risk Level={capa.risk_level}")

    print("\nAdvancing status...")
    capa = advance_status(capa.id, changed_by="admin")
    print(f"   New status: {capa.status}")

    print("\nAudit log:")
    for entry in get_audit_log(capa.id):
        print(f"   {entry}")
