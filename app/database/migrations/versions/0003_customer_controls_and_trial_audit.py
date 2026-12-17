"""customer activity/restriction timestamps, receipt review metadata, trial audit history

Revision ID: 0003
Revises: 0002
"""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

BigIntPK = sa.BigInteger().with_variant(sa.Integer(), "sqlite")
NOW = sa.func.now()


def upgrade() -> None:
    op.add_column("customers", sa.Column("last_activity_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("customers", sa.Column("ban_until", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_customers_last_activity_at", "customers", ["last_activity_at"])

    op.add_column("topups", sa.Column("receipt_file_unique_id", sa.String(256), nullable=True))
    op.add_column("topups", sa.Column("duplicate_receipt", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("topups", sa.Column("rejection_reason", sa.String(500), nullable=True))
    op.create_index("ix_topups_receipt_file_unique_id", "topups", ["receipt_file_unique_id"], unique=True)

    op.create_table(
        "trial_history",
        sa.Column("id", BigIntPK, primary_key=True, autoincrement=True),
        sa.Column("telegram_user_id", sa.BigInteger(), nullable=False),
        sa.Column("event_type", sa.String(24), nullable=False),
        sa.Column("actor_id", sa.BigInteger(), nullable=False),
        sa.Column("order_id", sa.BigInteger(), sa.ForeignKey("orders.id", ondelete="SET NULL"), nullable=True),
        sa.Column("note", sa.String(200), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW),
    )
    op.create_index("ix_trial_history_telegram_user_id", "trial_history", ["telegram_user_id"])
    op.create_index("ix_trial_history_user_created", "trial_history", ["telegram_user_id", "created_at"])


def downgrade() -> None:
    op.drop_table("trial_history")
    op.drop_index("ix_topups_receipt_file_unique_id", "topups")
    with op.batch_alter_table("topups") as batch:
        batch.drop_column("rejection_reason")
        batch.drop_column("duplicate_receipt")
        batch.drop_column("receipt_file_unique_id")
    op.drop_index("ix_customers_last_activity_at", "customers")
    with op.batch_alter_table("customers") as batch:
        batch.drop_column("ban_until")
        batch.drop_column("last_activity_at")
