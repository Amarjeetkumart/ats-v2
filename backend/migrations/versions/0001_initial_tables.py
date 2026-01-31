from alembic import op
import sqlalchemy as sa


revision = "0001_initial_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String, nullable=False, unique=True),
        sa.Column("hashed_password", sa.String, nullable=False),
        sa.Column("full_name", sa.String),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "job_descriptions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("content", sa.Text),
    )

    op.create_table(
        "resumes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("owner_id", sa.Integer),
        sa.Column("content", sa.Text),
    )

    op.create_table(
        "score_cards",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("score", sa.Integer),
    )


def downgrade():
    op.drop_table("score_cards")
    op.drop_table("resumes")
    op.drop_table("job_descriptions")
    op.drop_table("users")
