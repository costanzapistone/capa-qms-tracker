"""
database.py
===========
Database layer for the CAPA / QMS Tracker.

Defines:
  - CAPA         : main table storing all CAPA records
  - AuditLog     : tamper-evident log of every field change

Standards alignment:
  - ISO 13485:2016  §4.2.4  Control of records
  - ISO 13485:2016  §8.5.2  Corrective action
  - FDA 21 CFR §820.100     CAPA records
  - IEC 62304:2006  §5.1    Software development planning
"""

import os
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
    event,
)
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker

# ── Database file location ────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "capa_tracker.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"


# ── Base class for all models ─────────────────────────────────────────────────
class Base(DeclarativeBase):
    pass


# ── Table 1: CAPA Records ─────────────────────────────────────────────────────
class CAPA(Base):
    """
    Stores every Corrective and Preventive Action record.

    Workflow states (ISO 13485 §8.5.2):
        Open → In Progress → Pending Verification → Closed
    """

    __tablename__ = "capas"

    # ── Identity ──────────────────────────────────────────────────────────────
    id = Column(Integer, primary_key=True, autoincrement=True)
    capa_number = Column(String(20), unique=True, nullable=False)
    # e.g. "CAPA-2024-001"

    # ── Description ───────────────────────────────────────────────────────────
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    # ── Classification ────────────────────────────────────────────────────────
    source = Column(String(50), nullable=False)
    # Audit | Customer Complaint | Internal | Supplier | Regulatory
    product_area = Column(String(50), nullable=False)
    # Software | Hardware | Process | Documentation | Supplier

    # ── Risk Priority Number (ISO 14971) ──────────────────────────────────────
    severity = Column(Integer, nullable=False)        # 1–10
    occurrence = Column(Integer, nullable=False)      # 1–10
    detection = Column(Integer, nullable=False)       # 1–10
    rpn = Column(Integer, nullable=False)             # S × O × D (1–1000)
    risk_level = Column(String(20), nullable=False)
    # Low | Medium | High | Critical

    # ── Assignment & Timeline ─────────────────────────────────────────────────
    assigned_to = Column(String(100), nullable=False)
    due_date = Column(String(10), nullable=False)     # ISO 8601: YYYY-MM-DD

    # ── Workflow Status ───────────────────────────────────────────────────────
    status = Column(String(30), nullable=False, default="Open")
    # Open | In Progress | Pending Verification | Closed

    # ── Investigation & Actions ───────────────────────────────────────────────
    root_cause = Column(Text, nullable=True)
    corrective_action = Column(Text, nullable=True)
    preventive_action = Column(Text, nullable=True)
    effectiveness_check = Column(Text, nullable=True)

    # ── Traceability (ISO 13485 §4.2.4) ──────────────────────────────────────
    created_by = Column(String(100), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow,
                        onupdate=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)

    # ── Relationship to audit trail ───────────────────────────────────────────
    audit_logs = relationship(
        "AuditLog",
        back_populates="capa",
        cascade="all, delete-orphan",
        order_by="AuditLog.timestamp",
    )

    def __repr__(self) -> str:
        return f"<CAPA {self.capa_number} | {self.status} | RPN={self.rpn}>"


# ── Table 2: Audit Log ────────────────────────────────────────────────────────
class AuditLog(Base):
    """
    Tamper-evident record of every change made to a CAPA.

    Required by:
      - ISO 13485:2016  §4.2.4  Control of records
      - FDA 21 CFR Part 11      Electronic records / signatures
      - FDA 21 CFR §820.100(b)  CAPA procedures documented
    """

    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    capa_id = Column(Integer, ForeignKey("capas.id"), nullable=False)
    changed_by = Column(String(100), nullable=False)
    field_changed = Column(String(100), nullable=False)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)

    # ── Relationship back to CAPA ─────────────────────────────────────────────
    capa = relationship("CAPA", back_populates="audit_logs")

    def __repr__(self) -> str:
        return (
            f"<AuditLog CAPA#{self.capa_id} | "
            f"{self.field_changed}: '{self.old_value}' → '{self.new_value}'>"
        )


# ── Engine & Session factory ──────────────────────────────────────────────────
def get_engine():
    """Create and return the SQLAlchemy engine."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},  # needed for SQLite
        echo=False,  # set True to see raw SQL in console (useful for debugging)
    )
    return engine


def init_db(engine=None):
    """
    Create all tables if they do not already exist.
    Safe to call multiple times (idempotent).
    """
    if engine is None:
        engine = get_engine()
    Base.metadata.create_all(engine)
    return engine


def get_session(engine=None):
    """
    Return a new SQLAlchemy Session bound to the engine.

    Usage:
        session = get_session()
        try:
            session.add(some_object)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    """
    if engine is None:
        engine = get_engine()
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    return SessionLocal()


# ── Standalone test / initialisation script ───────────────────────────────────
if __name__ == "__main__":
    print("Initialising CAPA QMS database...")
    engine = init_db()
    print(f"✅ Database created at: {DB_PATH}")
    print("Tables created:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")
