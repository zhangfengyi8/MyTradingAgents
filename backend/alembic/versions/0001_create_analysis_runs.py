"""create analysis_runs table

Revision ID: 0001_create_analysis_runs
Revises: 
Create Date: 2026-04-05 22:30:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_create_analysis_runs"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "analysis_runs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("investment_amount", sa.Float(), nullable=False),
        sa.Column("analysis_date", sa.String(length=16), nullable=False),
        sa.Column("risk_profile", sa.String(length=32), nullable=False),
        sa.Column("investment_horizon", sa.String(length=32), nullable=False),
        sa.Column("result_json", sa.Text(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_analysis_runs_status", "analysis_runs", ["status"])


def downgrade() -> None:
    op.drop_index("ix_analysis_runs_status", table_name="analysis_runs")
    op.drop_table("analysis_runs")
