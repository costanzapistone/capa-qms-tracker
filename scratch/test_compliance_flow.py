from app.capa_manager import create_capa, get_audit_log, get_capa_by_id
from app.database import init_db

def run_compliance_test():
    # 1. Initialize DB
    init_db()
    
    print("--- STEP 1: Creating a new CAPA record ---")
    new_capa = create_capa(
        title="Hardware: Robotic arm joint friction detected",
        description="Increased resistance in J3 axis during calibration cycle.",
        source="Customer Complaint",
        product_area="Hardware",
        severity=7,
        occurrence=4,
        detection=5,
        assigned_to="Engineer Mario",
        due_date="2026-06-15",
        created_by="costanza_pistone"
    )
    
    print(f"DONE! New CAPA created: {new_capa.capa_number}")
    print(f"Status: {new_capa.status}")
    print(f"Calculated RPN: {new_capa.rpn} ({new_capa.risk_level})")
    
    print("\n--- STEP 2: Checking the Audit Log table ---")
    # This table is populated automatically by the manager!
    logs = get_audit_log(new_capa.id)
    
    if len(logs) > 0:
        print(f"Found {len(logs)} audit entries for this CAPA:")
        for log in logs:
            print(f"  - [{log.timestamp}] Field '{log.field_changed}' changed: " 
                  f"'{log.old_value}' -> '{log.new_value}' (By: {log.changed_by})")
    else:
        print("ERROR: No audit log found!")

if __name__ == "__main__":
    run_compliance_test()
