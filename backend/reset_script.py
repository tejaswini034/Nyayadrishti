# reset_database.py
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from app.core.config import settings

def reset_database():
    engine = create_engine(settings.DATABASE_URL)
    
    with engine.begin() as conn:
        # Disable triggers temporarily
        conn.execute(text("SET session_replication_role = 'replica';"))
        
        # Truncate all tables in correct order
        tables = [
            "lawyer_reminders",
            "lawyer_notes",
            "case_lawyers",
            "case_judges",
            "lawyer_performance",
            "judge_performance",
            "court_metrics",
            "lawyers",
            "judges",
            "hearings",
            "cases",
            "users"
        ]
        
        for table in tables:
            try:
                conn.execute(text(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE"))
                print(f"✓ Cleared {table}")
            except Exception as e:
                print(f"⚠ Could not clear {table}: {e}")
        
        # Re-enable triggers
        conn.execute(text("SET session_replication_role = 'origin';"))
    
    print("\n✅ Database reset complete!")
    print("Run: python load_all_data.py to reload all data")

if __name__ == "__main__":
    if not Path("app").exists():
        print("Run from backend directory")
        sys.exit(1)
    
    confirm = input("WARNING: This will delete ALL data. Type 'YES' to continue: ")
    if confirm == "YES":
        reset_database()
    else:
        print("Operation cancelled")