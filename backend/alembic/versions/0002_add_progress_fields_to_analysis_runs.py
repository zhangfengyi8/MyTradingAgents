"""add progress fields to analysis_runs

Revision ID: 0002_task_progress
Revises: 0001_create_analysis_runs
Create Date: 2026-04-06 16:30:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_task_progress"
down_revision = "0001_create_analysis_runs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("analysis_runs")}

    if "stage" not in columns:
        op.add_column(
            "analysis_runs",
            sa.Column("stage", sa.String(length=64), nullable=False, server_default="queued"),
        )
    if "progress" not in columns:
        op.add_column(
            "analysis_runs",
            sa.Column("progress", sa.Integer(), nullable=False, server_default="0"),
        )
    if "status_message" not in columns:
        op.add_column(
            "analysis_runs",
            sa.Column("status_message", sa.Text(), nullable=True),
        )

    op.execute(
        """
        UPDATE analysis_runs
        SET stage = CASE
            WHEN status = 'completed' THEN 'completed'
            WHEN status = 'failed' THEN 'failed'
            ELSE 'queued'
        END,
        progress = CASE
            WHEN status = 'completed' THEN 100
            WHEN status = 'failed' THEN 100
            ELSE 0
        END,
        status_message = CASE
            WHEN status = 'completed' THEN '分析已完成'
            WHEN status = 'failed' THEN '分析执行失败'
            ELSE '任务已进入队列'
        END
        """
    )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("analysis_runs")}

    if "status_message" in columns:
        op.drop_column("analysis_runs", "status_message")
    if "progress" in columns:
        op.drop_column("analysis_runs", "progress")
    if "stage" in columns:
        op.drop_column("analysis_runs", "stage")
