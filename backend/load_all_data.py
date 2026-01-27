#!/usr/bin/env python3
"""
Loads all 5 CSV files:
1. cases_cleaned.csv
2. cleaned_hearings.csv
3. court_metrics.csv
4. judge_performance.csv
5. lawyers_performance.csv
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy import create_engine, text

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

try:
    from app.core.config import settings
except ImportError:
    logger.error("Run this script from backend/ directory")
    sys.exit(1)

logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)

class DatabaseLoader:
    def __init__(self):
        self.engine = create_engine(settings.DATABASE_URL, echo=False)
        
        self.data_dir = BASE_DIR / "data"
        self.cleaned_dir = self.data_dir / "cleaned"
        self.simulated_dir = self.data_dir / "simulated"
        
        self._verify_directories()
    
    def _verify_directories(self):
        required_dirs = [self.data_dir, self.cleaned_dir, self.simulated_dir]
        for d in required_dirs:
            if not d.exists():
                raise FileNotFoundError(f"Missing directory: {d}")
        
        # Verify CSV files exist
        required_files = [
            self.cleaned_dir / "cases_cleaned.csv",
            self.cleaned_dir / "cleaned_hearings.csv",
            self.simulated_dir / "court_metrics.csv",
            self.simulated_dir / "judge_performance.csv",
            self.simulated_dir / "lawyers_performance.csv"
        ]
        
        for f in required_files:
            if not f.exists():
                logger.warning(f"Missing file: {f.name}")
    
    def check_connection(self) -> bool:
        try:
            with self.engine.connect() as conn:
                db_name = conn.execute(
                    text("SELECT current_database()")
                ).scalar()
                logger.info(f"✓ Connected to database: {db_name}")
            return True
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            return False
    
    def parse_date(self, value):
        if value is None:
            return None
        
        value = str(value).strip()
        if value.lower() in {"", "nan", "nat", "null", "none"}:
            return None
        
        try:
            # Handle dd/mm/yyyy format
            if "/" in value:
                parts = value.split("/")
                if len(parts) == 3:
                    day, month, year = parts
                    if len(year) == 2:
                        year = "20" + year
                    value = f"{year}-{month}-{day}"
            
            parsed = pd.to_datetime(value, errors="coerce")
            return None if pd.isna(parsed) else parsed
        except Exception:
            return None
    
    def _to_int(self, value):
        try:
            if pd.isna(value) or value in (None, "", "nan"):
                return None
            return int(float(value))
        except Exception:
            return None
    
    def _to_float(self, value):
        try:
            if pd.isna(value) or value in (None, "", "nan"):
                return None
            return float(value)
        except Exception:
            return None

    def load_cases(self) -> bool:
        csv_path = self.cleaned_dir / "cases_cleaned.csv"
        logger.info(f"Loading cases from {csv_path}")

        try:
            df = pd.read_csv(csv_path, dtype=str, low_memory=False)
            logger.info(f"Read {len(df):,} case rows")

            records = []

            for _, row in df.iterrows():
                cnr = str(row.get("cnr_number", "")).strip()
                if not cnr:
                    continue

                record = {
                    "cnr_number": cnr[:50],
                    "current_status": (str(row.get("current_status", "Pending")).strip().title()),
                    
                    "case_number": row.get("case_number"),
                    "combined_case_number": row.get("combined_case_number"),
                    "case_type": row.get("case_type"),
                    "court_name": row.get("court_name"),
                    "court_number": row.get("court_number"),
                    "name_of_high_court": row.get("name_of_high_court"),
                    "sync_date": self.parse_date(row.get("sync_date")),
                    
                    "current_stage": row.get("current_stage"),
                    "date_filed": self.parse_date(row.get("date_filed")),
                    "decision_date": self.parse_date(row.get("decision_date")),
                    "next_hearing_date": self.parse_date(row.get("next_hearing_date")),
                    
                    "disposal_days": self._to_float(row.get("disposal_days")),
                    "days_pending": self._to_int(row.get("days_pending")),
                    "urgency_score": self._to_int(row.get("urgency_score")),
                    
                    "assigned_judge_id": row.get("assigned_judge_id"),
                    "assigned_judge_name": row.get("assigned_judge_name"),
                    
                    "nature_of_disposal": row.get("nature_of_disposal"),
                    "nature_of_disposal_outcome": row.get("nature_of_disposal_outcome"),
                    "nature_of_disposal_binary": row.get("nature_of_disposal_binary"),
                    
                    "under_acts": row.get("under_acts"),
                    "under_sections": row.get("under_sections"),
                    
                    "filing_year": self._to_int(row.get("filing_year")),
                    "disposal_year": self._to_int(row.get("disposal_year")),
                    
                    "reopened_status": row.get("reopened_status"),
                    "reopened_date": self.parse_date(row.get("reopened_date")),
                    "reopening_grounds": row.get("reopening_grounds"),
                    "original_disposal_date": self.parse_date(row.get("original_disposal_date")),
                    "reopening_petition_number": row.get("reopening_petition_number"),
                    "reviewing_judge": row.get("reviewing_judge"),
                    
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc),
                    
                    "metadata_json": json.dumps({
                        k: str(v)
                        for k, v in row.items()
                        if pd.notna(v) and k not in [
                            "cnr_number", "current_status", "case_number", "combined_case_number",
                            "case_type", "court_name", "court_number", "name_of_high_court",
                            "sync_date", "current_stage", "date_filed", "decision_date",
                            "next_hearing_date", "disposal_days",
                            "days_pending", "urgency_score", "assigned_judge_id",
                            "assigned_judge_name", "nature_of_disposal", "nature_of_disposal_outcome",
                            "nature_of_disposal_binary", "under_acts", "under_sections",
                            "filing_year", "disposal_year", "reopened_status", "reopened_date",
                            "reopening_grounds", "original_disposal_date", "reopening_petition_number",
                            "reviewing_judge"
                        ]
                    }) or None,
                }

                records.append(record)

            with self.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE cases RESTART IDENTITY CASCADE"))

                batch_size = 1000
                for i in range(0, len(records), batch_size):
                    conn.execute(
                        text("""
                            INSERT INTO cases (
                                cnr_number, current_status, case_number, combined_case_number,
                                case_type, court_name, court_number, name_of_high_court,
                                sync_date, current_stage, date_filed, decision_date,
                                next_hearing_date, disposal_days,
                                days_pending, urgency_score, assigned_judge_id,
                                assigned_judge_name, nature_of_disposal, nature_of_disposal_outcome,
                                nature_of_disposal_binary, under_acts, under_sections,
                                filing_year, disposal_year, reopened_status, reopened_date,
                                reopening_grounds, original_disposal_date, reopening_petition_number,
                                reviewing_judge, metadata_json, created_at, updated_at
                            )
                            VALUES (
                                :cnr_number, :current_status, :case_number, :combined_case_number,
                                :case_type, :court_name, :court_number, :name_of_high_court,
                                :sync_date, :current_stage, :date_filed, :decision_date,
                                :next_hearing_date, :disposal_days,
                                :days_pending, :urgency_score, :assigned_judge_id,
                                :assigned_judge_name, :nature_of_disposal, :nature_of_disposal_outcome,
                                :nature_of_disposal_binary, :under_acts, :under_sections,
                                :filing_year, :disposal_year, :reopened_status, :reopened_date,
                                :reopening_grounds, :original_disposal_date, :reopening_petition_number,
                                :reviewing_judge, :metadata_json, :created_at, :updated_at
                            )
                        """),
                        records[i:i + batch_size],
                    )

            logger.info(f"✓ Loaded {len(records):,} cases")
            return True

        except Exception as e:
            logger.error(f"Failed to load cases: {e}")
            raise
    
    def load_hearings(self) -> bool:
        csv_path = self.cleaned_dir / "cleaned_hearings.csv"
        logger.info(f"Loading hearings from {csv_path}")

        try:
            df = pd.read_csv(csv_path, dtype=str, low_memory=False)
            logger.info(f"Read {len(df):,} hearing rows")

            records = []

            for _, row in df.iterrows():
                cnr = str(row.get("cnr_number", "")).strip()
                if not cnr:
                    continue

                record = {
                    "cnr_number": cnr[:50],
                    "hearing_id": row.get("hearing_id"),
                    "business_on_date": self.parse_date(row.get("business_on_date")),
                    "previous_hearing_date": self.parse_date(row.get("previous_hearing_date")),
                    "purpose_of_hearing": row.get("purpose_of_hearing"),
                    "stage": row.get("remapped_stages"),
                    
                    "petitioner_advocate": row.get("petitioner_advocate"),
                    "respondent_advocate": row.get("respondent_advocate"),
                    
                    "before_honourable_judge_one": row.get("before_honourable_judge_one"),
                    "before_honourable_judge_two": row.get("before_honourable_judge_two"),
                    "before_honourable_judge_three": row.get("before_honourable_judge_three"),
                    
                    "court_name": row.get("court_name"),
                    "court_type": row.get("court_type"),
                    "court_state": row.get("court_state"),
                    "court_hall_number": row.get("court_hall_number"),
                    "sync_date": self.parse_date(row.get("sync_date")),
                    "parsing_year": self._to_int(row.get("parsing_year")),
                    
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc),
                    
                    "metadata_json": json.dumps({
                        k: str(v)
                        for k, v in row.items()
                        if pd.notna(v) and k not in [
                            "cnr_number", "hearing_id", "business_on_date", "previous_hearing_date",
                            "purpose_of_hearing", "remapped_stages", "petitioner_advocate",
                            "respondent_advocate", "before_honourable_judge_one",
                            "before_honourable_judge_two", "before_honourable_judge_three",
                            "court_name", "court_type", "court_state", "court_hall_number",
                            "sync_date", "parsing_year"
                        ]
                    }) or None,
                }

                records.append(record)

            with self.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE hearings RESTART IDENTITY CASCADE"))

                batch_size = 1000
                for i in range(0, len(records), batch_size):
                    conn.execute(
                        text("""
                            INSERT INTO hearings (
                                cnr_number, hearing_id, business_on_date, previous_hearing_date,
                                purpose_of_hearing, stage, petitioner_advocate, respondent_advocate,
                                before_honourable_judge_one, before_honourable_judge_two,
                                before_honourable_judge_three, court_name, court_type, court_state,
                                court_hall_number, sync_date, parsing_year, metadata_json,
                                created_at, updated_at
                            )
                            VALUES (
                                :cnr_number, :hearing_id, :business_on_date, :previous_hearing_date,
                                :purpose_of_hearing, :stage, :petitioner_advocate, :respondent_advocate,
                                :before_honourable_judge_one, :before_honourable_judge_two,
                                :before_honourable_judge_three, :court_name, :court_type, :court_state,
                                :court_hall_number, :sync_date, :parsing_year, :metadata_json,
                                :created_at, :updated_at
                            )
                        """),
                        records[i:i + batch_size],
                    )

            logger.info(f"✓ Loaded {len(records):,} hearings")
            return True

        except Exception as e:
            logger.error(f"Failed to load hearings: {e}")
            raise
    
    def normalize_name(self, name: str) -> str:
        if not name or pd.isna(name):
            return ""
        return (
            str(name).upper()
            .replace(".", "_")
            .replace(",", "")
            .replace("'", "")
            .replace('"', '')
            .strip()
            .replace(" ", "_")
        )
    
    def extract_and_load_judges(self) -> bool:
        logger.info("Extracting judges from hearings")
        try:
            with self.engine.begin() as conn:
                result = conn.execute(text("""
                    SELECT DISTINCT before_honourable_judge_one AS name
                    FROM hearings
                    WHERE before_honourable_judge_one IS NOT NULL
                    AND before_honourable_judge_one != ''

                    UNION

                    SELECT DISTINCT before_honourable_judge_two
                    FROM hearings
                    WHERE before_honourable_judge_two IS NOT NULL
                    AND before_honourable_judge_two != ''

                    UNION

                    SELECT DISTINCT before_honourable_judge_three
                    FROM hearings
                    WHERE before_honourable_judge_three IS NOT NULL
                    AND before_honourable_judge_three != ''
                """))
                
                rows = result.fetchall()
                names = set()
                
                for row in rows:
                    name = row[0]  # Access by index instead of attribute
                    if name and str(name).strip():
                        names.add(str(name).strip())

                logger.info(f"Found {len(names):,} unique judge names")

                counter = 1
                seen = set()

                for name in sorted(names):
                    normalized = self.normalize_name(name)

                    if not normalized or normalized in seen:
                        continue

                    seen.add(normalized)

                    conn.execute(
                        text("""
                            INSERT INTO judges (
                                judge_code,
                                name,
                                normalized_name,
                                user_id,
                                created_at
                            )
                            VALUES (
                                :judge_code,
                                :name,
                                :normalized_name,
                                :user_id,
                                :created_at
                            )
                            ON CONFLICT (normalized_name) DO NOTHING
                        """),
                        {
                            "judge_code": f"J{counter:04d}",
                            "name": name,
                            "normalized_name": normalized,
                            "user_id": None,
                            "created_at": datetime.now(timezone.utc),
                        }
                    )

                    counter += 1

            logger.info(f"✓ Loaded {counter - 1:,} judges")
            return True

        except Exception as e:
            logger.error(f"Failed to extract/load judges: {e}")
            raise
    
    def extract_and_load_lawyers(self) -> bool:
        logger.info("Extracting lawyers from hearings")

        try:
                with self.engine.begin() as conn:
                    result = conn.execute(text("""
                        SELECT DISTINCT petitioner_advocate AS name
                        FROM hearings
                        WHERE petitioner_advocate IS NOT NULL 
                        AND petitioner_advocate != ''
                        AND petitioner_advocate != '#NAME?'

                        UNION

                        SELECT DISTINCT respondent_advocate
                        FROM hearings
                        WHERE respondent_advocate IS NOT NULL 
                        AND respondent_advocate != ''
                        AND respondent_advocate != '#NAME?'
                    """))
                    
                    rows = result.fetchall()
                    names = set()
                    
                    for row in rows:
                        name = row[0]  # Access by index instead of attribute
                        if name and str(name).strip() and str(name).strip() != '#NAME?':
                            names.add(str(name).strip())

                    logger.info(f"Found {len(names):,} unique lawyers")

                    # Get the highest existing lawyer_code to continue from
                    max_code_result = conn.execute(
                        text("SELECT MAX(lawyer_code) FROM lawyers")
                    )
                    max_code = max_code_result.scalar()
                    
                    if max_code and max_code.startswith('L'):
                        try:
                            counter = int(max_code[1:]) + 1
                        except ValueError:
                            counter = 1
                    else:
                        counter = 1

                    seen = set()

                    for name in sorted(names):
                        if name == '#NAME?' or not name:
                            continue
                            
                        normalized = self.normalize_name(name)

                        if not normalized or normalized in seen:
                            continue

                        seen.add(normalized)

                        # Check if this normalized_name already exists
                        exists_result = conn.execute(
                            text("SELECT 1 FROM lawyers WHERE normalized_name = :normalized"),
                            {"normalized": normalized}
                        )
                        
                        if exists_result.fetchone():
                            continue  # Skip, already exists

                        conn.execute(
                            text("""
                                INSERT INTO lawyers (
                                    lawyer_code, name, normalized_name, user_id, created_at
                                )
                                VALUES (
                                    :lawyer_code, :name, :normalized_name, :user_id, :created_at
                                )
                                ON CONFLICT (normalized_name) DO NOTHING
                            """),
                            {
                                "lawyer_code": f"L{counter:04d}",
                                "name": name,
                                "normalized_name": normalized,
                                "user_id": None,
                                "created_at": datetime.now(timezone.utc),
                            }
                        )
                        counter += 1
                        
                logger.info(f"✓ Loaded {counter - 1:,} lawyers")
                return True

        except Exception as e:
                logger.error(f"Failed to extract/load lawyers: {e}")
                raise

    def populate_case_judges(self) -> bool:
        logger.info("Populating case_judges table")

        try:
            with self.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE case_judges RESTART IDENTITY"))

                # Build judge lookup - access by index
                judges_result = conn.execute(text("SELECT id, normalized_name FROM judges"))
                judges = {}
                for row in judges_result:
                    judges[row[1]] = row[0]  # normalized_name at index 1, id at index 0

                hearings_result = conn.execute(text("""
                    SELECT
                        cnr_number,
                        before_honourable_judge_one,
                        before_honourable_judge_two,
                        before_honourable_judge_three
                    FROM hearings
                    WHERE cnr_number IS NOT NULL
                """))
                hearings = hearings_result.fetchall()

                records = []

                for h in hearings:
                    cnr = h[0]  # cnr_number at index 0
                    
                    # Judge 1 at index 1
                    if h[1]:  # before_honourable_judge_one
                        normalized = self.normalize_name(h[1])
                        judge_id = judges.get(normalized)
                        if judge_id:
                            records.append({
                                "cnr_number": cnr,
                                "judge_id": judge_id,
                                "bench_position": 1,
                                "created_at": datetime.now(timezone.utc),
                            })
                    
                    # Judge 2 at index 2
                    if h[2]:  # before_honourable_judge_two
                        normalized = self.normalize_name(h[2])
                        judge_id = judges.get(normalized)
                        if judge_id:
                            records.append({
                                "cnr_number": cnr,
                                "judge_id": judge_id,
                                "bench_position": 2,
                                "created_at": datetime.now(timezone.utc),
                            })
                    
                    # Judge 3 at index 3
                    if h[3]:  # before_honourable_judge_three
                        normalized = self.normalize_name(h[3])
                        judge_id = judges.get(normalized)
                        if judge_id:
                            records.append({
                                "cnr_number": cnr,
                                "judge_id": judge_id,
                                "bench_position": 3,
                                "created_at": datetime.now(timezone.utc),
                            })

                if records:
                    conn.execute(
                        text("""
                            INSERT INTO case_judges (
                                cnr_number,
                                judge_id,
                                bench_position,
                                created_at
                            )
                            VALUES (
                                :cnr_number,
                                :judge_id,
                                :bench_position,
                                :created_at
                            )
                        """),
                        records,
                    )

                logger.info(f"✓ Created {len(records):,} case-judge links")
                return True

        except Exception as e:
            logger.error(f"Failed to populate case_judges: {e}")
            raise

    def populate_case_lawyers(self) -> bool:
        logger.info("Populating case_lawyers table")

        try:
            with self.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE case_lawyers RESTART IDENTITY"))

                # Build lawyer lookup - access by index
                lawyers_result = conn.execute(text("SELECT id, normalized_name FROM lawyers"))
                lawyers = {}
                for row in lawyers_result:
                    lawyers[row[1]] = row[0]  # normalized_name at index 1, id at index 0

                hearings_result = conn.execute(text("""
                    SELECT
                        cnr_number,
                        petitioner_advocate,
                        respondent_advocate
                    FROM hearings
                    WHERE cnr_number IS NOT NULL
                """))
                hearings = hearings_result.fetchall()

                records = []

                for h in hearings:
                    cnr = h[0]  # cnr_number at index 0
                    
                    # Petitioner advocate at index 1
                    if h[1]:  # petitioner_advocate
                        normalized = self.normalize_name(h[1])
                        lawyer_id = lawyers.get(normalized)
                        if lawyer_id:
                            records.append({
                                "cnr_number": cnr,
                                "lawyer_id": lawyer_id,
                                "side": "petitioner",
                                "created_at": datetime.now(timezone.utc),
                            })
                    
                    # Respondent advocate at index 2
                    if h[2]:  # respondent_advocate
                        normalized = self.normalize_name(h[2])
                        lawyer_id = lawyers.get(normalized)
                        if lawyer_id:
                            records.append({
                                "cnr_number": cnr,
                                "lawyer_id": lawyer_id,
                                "side": "respondent",
                                "created_at": datetime.now(timezone.utc),
                            })

                if records:
                    conn.execute(
                        text("""
                            INSERT INTO case_lawyers (
                                cnr_number,
                                lawyer_id,
                                side,
                                created_at
                            )
                            VALUES (
                                :cnr_number,
                                :lawyer_id,
                                :side,
                                :created_at
                            )
                        """),
                        records,
                    )

                logger.info(f"✓ Created {len(records):,} case-lawyer links")
                return True

        except Exception as e:
            logger.error(f"Failed to populate case_lawyers: {e}")
            raise

    def load_court_metrics(self) -> bool:
        logger.info("Loading court metrics")

        csv_path = self.simulated_dir / "court_metrics.csv"
        if not csv_path.exists():
            logger.warning("Court metrics CSV missing, skipping")
            return True

        try:
            df = pd.read_csv(csv_path, dtype=str)

            records = []
            for _, row in df.iterrows():
                record = {
                    "metric_type": "monthly_performance",
                    "year": self._to_int(row.get("year")),
                    "month": self._to_int(row.get("month")),
                    "cases_filed": self._to_int(row.get("cases_filed")),
                    "cases_disposed": self._to_int(row.get("cases_disposed")),
                    "pending_cases": self._to_int(row.get("pending_cases")),
                    "clearance_rate": self._to_float(row.get("clearance_rate")),
                    "avg_disposal_days": self._to_float(row.get("avg_disposal_days")),
                    "metadata_json": json.dumps({
                        k: str(v)
                        for k, v in row.items()
                        if pd.notna(v) and k not in [
                            "year", "month", "cases_filed", "cases_disposed",
                            "pending_cases", "clearance_rate", "avg_disposal_days"
                        ]
                    }) or None,
                }
                
                if record["year"] and record["month"]:
                    records.append(record)

            with self.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE court_metrics"))
                if records:
                    conn.execute(
                        text("""
                            INSERT INTO court_metrics (
                                metric_type, year, month,
                                cases_filed, cases_disposed, pending_cases,
                                clearance_rate, avg_disposal_days,
                                metadata_json
                            )
                            VALUES (
                                :metric_type, :year, :month,
                                :cases_filed, :cases_disposed, :pending_cases,
                                :clearance_rate, :avg_disposal_days,
                                :metadata_json
                            )
                        """),
                        records,
                    )

            logger.info(f"✓ Loaded {len(records):,} court metric rows")
            return True

        except Exception as e:
            logger.error(f"Failed to load court metrics: {e}")
            raise

    def load_judge_performance(self) -> bool:
        logger.info("Loading judge performance")

        csv_path = self.simulated_dir / "judge_performance.csv"
        if not csv_path.exists():
            logger.warning("Judge performance CSV missing, skipping")
            return True

        try:
            df = pd.read_csv(csv_path, dtype=str)
            records = []

            for _, row in df.iterrows():
                record = {
                    "judge_id": row.get("judge_id"),
                    "judge_name": row.get("judge_name"),
                    "period": self._to_int(row.get("period")),
                    "efficiency_score": self._to_float(row.get("efficiency_score")),
                    "specialization": row.get("specialization"),
                    "cases_disposed": self._to_int(row.get("cases_disposed")),
                    "pending_cases": self._to_int(row.get("pending_cases")),
                    "clearance_rate": self._to_float(row.get("clearance_rate")),
                    "avg_disposal_days": self._to_float(row.get("avg_disposal_days")),
                    "metadata_json": json.dumps({
                        k: str(v)
                        for k, v in row.items()
                        if pd.notna(v) and k not in [
                            "judge_id", "judge_name", "period", "efficiency_score",
                            "specialization", "cases_disposed", "pending_cases",
                            "clearance_rate", "avg_disposal_days"
                        ]
                    }) or None,
                }
                
                if record["judge_name"]:
                    records.append(record)

            with self.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE judge_performance"))
                if records:
                    conn.execute(
                        text("""
                            INSERT INTO judge_performance (
                                judge_id, judge_name, period,
                                efficiency_score, specialization,
                                cases_disposed, pending_cases,
                                clearance_rate, avg_disposal_days,
                                metadata_json
                            )
                            VALUES (
                                :judge_id, :judge_name, :period,
                                :efficiency_score, :specialization,
                                :cases_disposed, :pending_cases,
                                :clearance_rate, :avg_disposal_days,
                                :metadata_json
                            )
                        """),
                        records,
                    )

            logger.info(f"✓ Loaded {len(records):,} judge performance rows")
            return True

        except Exception as e:
            logger.error(f"Failed to load judge performance: {e}")
            raise

    def load_lawyers_performance(self) -> bool:
        logger.info("Loading lawyers performance")

        csv_path = self.simulated_dir / "lawyers_performance.csv"
        if not csv_path.exists():
            logger.warning("Lawyers performance CSV missing, skipping")
            return True

        try:
            df = pd.read_csv(csv_path, dtype=str)
            records = []

            for _, row in df.iterrows():
                record = {
                    "lawyer_id": row.get("lawyer_id"),
                    "lawyer_name": row.get("lawyer_name"),
                    "practice_areas": row.get("practice_areas"),
                    "years_experience": self._to_int(row.get("years_experience")),
                    "active_cases": self._to_int(row.get("active_cases")),
                    "success_rate": self._to_float(row.get("success_rate")),
                    "firm_name": row.get("firm_name"),
                    "metadata_json": json.dumps({
                        k: str(v)
                        for k, v in row.items()
                        if pd.notna(v) and k not in [
                            "lawyer_id", "lawyer_name", "practice_areas",
                            "years_experience", "active_cases", "success_rate",
                            "firm_name"
                        ]
                    }) or None,
                }
                
                if record["lawyer_name"]:
                    records.append(record)

            with self.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE lawyer_performance"))
                if records:
                    conn.execute(
                        text("""
                            INSERT INTO lawyer_performance (
                                lawyer_id, lawyer_name, practice_areas,
                                years_experience, active_cases,
                                success_rate, firm_name,
                                metadata_json
                            )
                            VALUES (
                                :lawyer_id, :lawyer_name, :practice_areas,
                                :years_experience, :active_cases,
                                :success_rate, :firm_name,
                                :metadata_json
                            )
                        """),
                        records,
                    )

            logger.info(f"✓ Loaded {len(records):,} lawyer performance rows")
            return True

        except Exception as e:
            logger.error(f"Failed to load lawyers performance: {e}")
            raise
    
    def provision_users_for_judges(self) -> bool:
        logger.info("Provisioning judge user accounts")

        try:
            with self.engine.begin() as conn:
                judges_result = conn.execute(
                    text("""
                        SELECT id, name, normalized_name, user_id
                        FROM judges
                    """)
                )
                judges = judges_result.fetchall()

                created = 0

                for judge in judges:
                    # Access by index: id=0, name=1, normalized_name=2, user_id=3
                    if judge[3]:  # user_id is not None
                        continue

                    # Check if user exists
                    user_result = conn.execute(
                        text("SELECT id FROM users WHERE username = :u"),
                        {"u": judge[2]}  # normalized_name at index 2
                    )
                    user = user_result.fetchone()

                    if not user:
                        # Create new user
                        result = conn.execute(
                            text("""
                                INSERT INTO users (
                                    username,
                                    password_hash,
                                    role,
                                    name,
                                    is_first_login,
                                    is_active,
                                    court,
                                    specialization,
                                    created_at,
                                    updated_at
                                )
                                VALUES (
                                    :username,
                                    :password_hash,
                                    'judge',
                                    :name,
                                    TRUE,
                                    TRUE,
                                    :court,
                                    :specialization,
                                    :now,
                                    :now
                                )
                                RETURNING id
                            """),
                            {
                                "username": judge[2],  # normalized_name
                                "password_hash": settings.DEFAULT_JUDGE_INITIAL_PASSWORD,
                                "name": judge[1],  # name
                                "court": "Principal Bench at Bengaluru",
                                "specialization": "Civil",
                                "now": datetime.now(timezone.utc),
                            }
                        )
                        user = result.fetchone()
                        created += 1

                    # Update judge with user_id
                    conn.execute(
                        text("""
                            UPDATE judges
                            SET user_id = :user_id
                            WHERE id = :judge_id
                        """),
                        {
                            "user_id": user[0],  # id at index 0
                            "judge_id": judge[0],  # id at index 0
                        }
                    )

                logger.info(f"✓ Provisioned {created:,} judge users")
                return True

        except Exception as e:
            logger.error(f"Failed to provision judge users: {e}")
            raise

    
    def provision_users_for_lawyers(self) -> bool:
        logger.info("Provisioning lawyer user accounts")

        try:
            with self.engine.begin() as conn:
                lawyers_result = conn.execute(
                    text("""
                        SELECT id, name, normalized_name, user_id
                        FROM lawyers
                    """)
                )
                lawyers = lawyers_result.fetchall()

                created = 0

                for lawyer in lawyers:
                    # Access by index: id=0, name=1, normalized_name=2, user_id=3
                    if lawyer[3]:  # user_id is not None
                        continue

                    # Check if user exists
                    user_result = conn.execute(
                        text("SELECT id FROM users WHERE username = :u"),
                        {"u": lawyer[2]}  # normalized_name at index 2
                    )
                    user = user_result.fetchone()

                    if not user:
                        # Create new user
                        result = conn.execute(
                            text("""
                                INSERT INTO users (
                                    username,
                                    password_hash,
                                    role,
                                    name,
                                    is_first_login,
                                    is_active,
                                    created_at,
                                    updated_at
                                )
                                VALUES (
                                    :username,
                                    :password_hash,
                                    'lawyer',
                                    :name,
                                    TRUE,
                                    TRUE,
                                    :now,
                                    :now
                                )
                                RETURNING id
                            """),
                            {
                                "username": lawyer[2],  # normalized_name
                                "password_hash": settings.DEFAULT_LAWYER_INITIAL_PASSWORD,
                                "name": lawyer[1],  # name
                                "now": datetime.now(timezone.utc),
                            }
                        )
                        user = result.fetchone()
                        created += 1

                    # Update lawyer with user_id
                    conn.execute(
                        text("""
                            UPDATE lawyers
                            SET user_id = :user_id
                            WHERE id = :lawyer_id
                        """),
                        {
                            "user_id": user[0],  # id at index 0
                            "lawyer_id": lawyer[0],  # id at index 0
                        }
                    )

                logger.info(f"✓ Provisioned {created:,} lawyer users")
                return True

        except Exception as e:
            logger.error(f"Failed to provision lawyer users: {e}")
            raise

    
    def verify_data_integrity(self):
        logger.info("Running final integrity checks")

        with self.engine.connect() as conn:
            logger.info(f"Cases: {conn.execute(text('SELECT COUNT(*) FROM cases')).scalar():,}")
            logger.info(f"Hearings: {conn.execute(text('SELECT COUNT(*) FROM hearings')).scalar():,}")
            logger.info(f"Judges: {conn.execute(text('SELECT COUNT(*) FROM judges')).scalar():,}")
            logger.info(f"Lawyers: {conn.execute(text('SELECT COUNT(*) FROM lawyers')).scalar():,}")
            logger.info(f"Users: {conn.execute(text('SELECT COUNT(*) FROM users')).scalar():,}")
            logger.info(f"Case-Judge links: {conn.execute(text('SELECT COUNT(*) FROM case_judges')).scalar():,}")
            logger.info(f"Case-Lawyer links: {conn.execute(text('SELECT COUNT(*) FROM case_lawyers')).scalar():,}")
            logger.info(f"Court Metrics: {conn.execute(text('SELECT COUNT(*) FROM court_metrics')).scalar():,}")
            logger.info(f"Judge Performance: {conn.execute(text('SELECT COUNT(*) FROM judge_performance')).scalar():,}")
            logger.info(f"Lawyer Performance: {conn.execute(text('SELECT COUNT(*) FROM lawyer_performance')).scalar():,}")
            logger.info(f"Lawyer Notes: {conn.execute(text('SELECT COUNT(*) FROM lawyer_notes')).scalar():,}")
            logger.info(f"Lawyer Reminders: {conn.execute(text('SELECT COUNT(*) FROM lawyer_reminders')).scalar():,}")
    
    def run_all(self):
        print("\n" + "="*70)
        print("NYAYADRISHTI 2.0 – FULL DATABASE INITIALIZATION")
        print("="*70)
        
        if not self.check_connection():
            return False
        
        try:
            # Load main data
            self.load_cases()
            self.load_hearings()
            
            # Extract and create entities
            self.extract_and_load_judges()
            self.extract_and_load_lawyers()
            
            # Create relationships
            self.populate_case_judges()
            self.populate_case_lawyers()
            
            # Provision users
            self.provision_users_for_judges()
            self.provision_users_for_lawyers()
            
            # Load performance data
            self.load_court_metrics()
            self.load_judge_performance()
            self.load_lawyers_performance()
            
            # Verify everything
            self.verify_data_integrity()
            
            print("\n" + "="*70)
            print("DATABASE INITIALIZATION COMPLETE")
            print("="*70)
            
            print("\nDefault credentials:")
            print(f"  Judges  → {settings.DEFAULT_JUDGE_INITIAL_PASSWORD}")
            print(f"  Lawyers → {settings.DEFAULT_LAWYER_INITIAL_PASSWORD}")
            print("\nAccess dashboards at:")
            print("  Judge Dashboard:  http://localhost:3000/judge-dashboard")
            print("  Lawyer Dashboard: http://localhost:3000/lawyer-dashboard")
            
            return True
            
        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            raise


if __name__ == "__main__":
    if not Path("app").exists() or not Path("data").exists():
        logger.error("Run this script from the backend directory")
        sys.exit(1)
    
    try:
        loader = DatabaseLoader()
        loader.run_all()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.exception("Fatal error during data load")
        sys.exit(1)