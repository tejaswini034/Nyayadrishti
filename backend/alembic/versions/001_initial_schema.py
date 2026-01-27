"""Initial schema for Nyayadrishti 2.0

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-01-11
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # -------------------------
    # USERS (auth only)
    # -------------------------
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("username", sa.String(100), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("email", sa.String(255)),           # null
        sa.Column("is_first_login", sa.Boolean, default=True),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("court", sa.String(255)),
        sa.Column("court_hall", sa.String(100)),
        sa.Column("specialization", sa.String(255)),
        sa.Column("practice_areas", sa.Text),
        sa.Column("years_experience", sa.Integer),
        sa.Column("firm_name", sa.String(255)),
        sa.Column("metadata_json", sa.JSON),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    # -------------------------
    # CASES (search + analytics)
    # -------------------------
    op.create_table(
        "cases",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("cnr_number", sa.String(50), nullable=False, unique=True),
        sa.Column("case_number", sa.String(50)),
        sa.Column("combined_case_number", sa.String(100)),
        sa.Column("case_type", sa.String(100)),
        sa.Column("court_name", sa.String(255)),
        sa.Column("court_number", sa.String(50)),
        sa.Column("name_of_high_court", sa.String(255)),
        sa.Column("sync_date", sa.DateTime),
        sa.Column("current_status", sa.String(50), nullable=False),
        sa.Column("current_stage", sa.String(100)),
        sa.Column("date_filed", sa.DateTime),
        sa.Column("decision_date", sa.DateTime),
        sa.Column("registration_date", sa.DateTime),
        sa.Column("next_hearing_date", sa.DateTime),
        sa.Column("disposal_days", sa.Float),
        sa.Column("days_pending", sa.Integer),
        sa.Column("urgency_score", sa.Integer),
        sa.Column("assigned_judge_id", sa.String(50)),
        sa.Column("assigned_judge_name", sa.String(200)),
        sa.Column("nature_of_disposal", sa.String(255)),
        sa.Column("nature_of_disposal_outcome", sa.String(255)),
        sa.Column("nature_of_disposal_binary", sa.String(50)),
        sa.Column("under_acts", sa.Text),
        sa.Column("under_sections", sa.Text),
        sa.Column("filing_year", sa.Integer),
        sa.Column("disposal_year", sa.Integer),
        sa.Column("reopened_status", sa.String(50)),
        sa.Column("reopened_date", sa.DateTime),
        sa.Column("reopening_grounds", sa.String(255)),
        sa.Column("original_disposal_date", sa.DateTime),
        sa.Column("reopening_petition_number", sa.String(100)),
        sa.Column("reviewing_judge", sa.String(200)),
        sa.Column("metadata_json", sa.JSON),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_index("idx_case_cnr", "cases", ["cnr_number"])
    op.create_index("idx_case_status", "cases", ["current_status"])
    op.create_index("idx_case_stage", "cases", ["current_stage"])

    # -------------------------
    # HEARINGS (ground truth)
    # -------------------------
    op.create_table(
        "hearings",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("cnr_number", sa.String(50), nullable=False),
        sa.Column("hearing_id", sa.String(100)),
        sa.Column("business_on_date", sa.DateTime),
        sa.Column("previous_hearing_date", sa.DateTime),
        sa.Column("purpose_of_hearing", sa.String(500)),
        sa.Column("stage", sa.String(100)),
        sa.Column("petitioner_advocate", sa.String(255)),
        sa.Column("respondent_advocate", sa.String(255)),
        sa.Column("before_honourable_judge_one", sa.String(200)),
        sa.Column("before_honourable_judge_two", sa.String(200)),
        sa.Column("before_honourable_judge_three", sa.String(200)),
        sa.Column("court_name", sa.String(255)),
        sa.Column("court_type", sa.String(50)),
        sa.Column("court_state", sa.String(100)),
        sa.Column("court_hall_number", sa.String(50)),
        sa.Column("sync_date", sa.DateTime),
        sa.Column("parsing_year", sa.Integer),
        sa.Column("metadata_json", sa.JSON),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_index("idx_hearing_cnr", "hearings", ["cnr_number"])

    # -------------------------
    # JUDGES / LAWYERS
    # -------------------------
    op.create_table(
        "judges",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("judge_code", sa.String(20), unique=True, nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("normalized_name", sa.String(200), unique=True, nullable=False),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "lawyers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("lawyer_code", sa.String(20), unique=True, nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("normalized_name", sa.String(200), unique=True, nullable=False),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime),
    )

    # -------------------------
    # CASE ↔ JUDGE / LAWYER
    # -------------------------
    op.create_table(
        "case_judges",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("cnr_number", sa.String(50), nullable=False),
        sa.Column("judge_id", sa.Integer, sa.ForeignKey("judges.id"), nullable=False),
        sa.Column("bench_position", sa.Integer),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "case_lawyers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("cnr_number", sa.String(50), nullable=False),
        sa.Column("lawyer_id", sa.Integer, sa.ForeignKey("lawyers.id"), nullable=False),
        sa.Column("side", sa.String(20)),
        sa.Column("created_at", sa.DateTime),
    )

    # -------------------------
    # ANALYTICS
    # -------------------------
    op.create_table(
        "court_metrics",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("metric_type", sa.String(50)),
        sa.Column("year", sa.Integer),
        sa.Column("month", sa.Integer),
        sa.Column("cases_filed", sa.Integer),
        sa.Column("cases_disposed", sa.Integer),
        sa.Column("pending_cases", sa.Integer),
        sa.Column("clearance_rate", sa.Float),
        sa.Column("avg_disposal_days", sa.Float),
        sa.Column("metadata_json", sa.JSON),
    )

    op.create_table(
        "judge_performance",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("judge_id", sa.String(50)),
        sa.Column("judge_name", sa.String(200)),
        sa.Column("period", sa.Integer),
        sa.Column("efficiency_score", sa.Float),
        sa.Column("specialization", sa.String(255)),
        sa.Column("cases_disposed", sa.Integer),
        sa.Column("pending_cases", sa.Integer),
        sa.Column("clearance_rate", sa.Float),
        sa.Column("avg_disposal_days", sa.Float),
        sa.Column("metadata_json", sa.JSON),
    )

    op.create_table(
        "lawyer_performance",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("lawyer_id", sa.String(50)),
        sa.Column("lawyer_name", sa.String(200)),
        sa.Column("practice_areas", sa.String(255)),
        sa.Column("years_experience", sa.Integer),
        sa.Column("active_cases", sa.Integer),
        sa.Column("success_rate", sa.Float),
        sa.Column("firm_name", sa.String(255)),
        sa.Column("metadata_json", sa.JSON),
    )

    # -------------------------
    # NOTES / REMINDERS
    # -------------------------
    op.create_table(
        "lawyer_notes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("lawyer_name", sa.String(200), nullable=False),
        sa.Column("cnr_number", sa.String(50), nullable=False),
        sa.Column("notes", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "lawyer_reminders",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("lawyer_name", sa.String(200), nullable=False),
        sa.Column("cnr_number", sa.String(50), nullable=False),
        sa.Column("reminder_date", sa.DateTime, nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("priority", sa.String(20)),
        sa.Column("is_completed", sa.Boolean),
        sa.Column("created_at", sa.DateTime),
    )


def downgrade() -> None:
    op.drop_table("lawyer_reminders")
    op.drop_table("lawyer_notes")
    op.drop_table("lawyer_performance")
    op.drop_table("judge_performance")
    op.drop_table("court_metrics")
    op.drop_table("case_lawyers")
    op.drop_table("case_judges")
    op.drop_table("lawyers")
    op.drop_table("judges")
    op.drop_table("hearings")
    op.drop_table("cases")
    op.drop_table("users")
