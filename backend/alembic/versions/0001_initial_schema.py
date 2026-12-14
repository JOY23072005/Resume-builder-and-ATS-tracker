"""Initial schema mirroring the live Aiven database.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-15

Only the four resume-builder tables are managed here. The Aiven `defaultdb`
instance also contains unrelated tables (api_clients, chat_*, ats_scores,
email_verifications); this migration never creates, alters or drops them.

For an existing database that already matches this schema, run
`alembic stamp 0001_initial` instead of `alembic upgrade head`.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

JSONB = postgresql.JSONB(astext_type=sa.Text())
UUID = postgresql.UUID(as_uuid=True)

SECTION_ORDER_DEFAULT = (
    "'[{\"id\": \"experience\", \"visible\": true}, "
    "{\"id\": \"projects\", \"visible\": true}, "
    "{\"id\": \"education\", \"visible\": true}, "
    "{\"id\": \"skills\", \"visible\": true}, "
    "{\"id\": \"achievements\", \"visible\": true}]'::jsonb"
)


def upgrade() -> None:
    # Aiven's defaultdb already has these; IF NOT EXISTS keeps fresh databases equal.
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    op.create_table(
        "users",
        sa.Column(
            "id",
            UUID,
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=True),
        sa.Column("avatar_url", sa.Text(), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True, server_default=sa.text("now()")),
        sa.Column("is_verified", sa.Boolean(), nullable=True, server_default=sa.text("false")),
        sa.Column("verified_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("google_id", sa.Text(), nullable=True),
        sa.UniqueConstraint("email", name="users_email_key"),
        sa.UniqueConstraint("google_id", name="users_google_id_key"),
    )

    op.create_table(
        "resumes",
        sa.Column(
            "id",
            UUID,
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "user_id",
            UUID,
            sa.ForeignKey("users.id", ondelete="CASCADE", name="resumes_user_id_fkey"),
            nullable=True,
        ),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("slug", sa.Text(), nullable=True),
        sa.Column("template", sa.Text(), nullable=True, server_default=sa.text("'classic'")),
        sa.Column("is_public", sa.Boolean(), nullable=True, server_default=sa.text("false")),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True, server_default=sa.text("now()")),
        sa.Column(
            "density",
            sa.String(length=20),
            nullable=True,
            server_default=sa.text("'comfortable'"),
        ),
        sa.UniqueConstraint("slug", name="resumes_slug_key"),
    )
    op.create_index("idx_resume_slug", "resumes", ["slug"])
    op.create_index("idx_resume_user", "resumes", ["user_id"])

    op.create_table(
        "resume_data",
        sa.Column(
            "resume_id",
            UUID,
            sa.ForeignKey("resumes.id", ondelete="CASCADE", name="resume_data_resume_id_fkey"),
            primary_key=True,
        ),
        sa.Column(
            "basics", JSONB, nullable=True, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column(
            "education", JSONB, nullable=True, server_default=sa.text("'[]'::jsonb")
        ),
        sa.Column(
            "experience", JSONB, nullable=True, server_default=sa.text("'[]'::jsonb")
        ),
        sa.Column(
            "projects", JSONB, nullable=True, server_default=sa.text("'[]'::jsonb")
        ),
        sa.Column("skills", JSONB, nullable=True, server_default=sa.text("'[]'::jsonb")),
        sa.Column(
            "achievements", JSONB, nullable=True, server_default=sa.text("'[]'::jsonb")
        ),
        sa.Column(
            "section_order",
            JSONB,
            nullable=True,
            server_default=sa.text(SECTION_ORDER_DEFAULT),
        ),
    )

    op.create_table(
        "otp_codes",
        sa.Column(
            "id",
            UUID,
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "user_id",
            UUID,
            sa.ForeignKey("users.id", ondelete="CASCADE", name="otp_codes_user_id_fkey"),
            nullable=False,
        ),
        sa.Column("otp", sa.String(length=6), nullable=False),
        sa.Column("purpose", sa.String(length=20), nullable=False),
        sa.Column("expires_at", sa.TIMESTAMP(), nullable=False),
        sa.Column("verified", sa.Boolean(), nullable=True, server_default=sa.text("false")),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True, server_default=sa.text("now()")),
    )


def downgrade() -> None:
    # Extensions are intentionally left in place: this Aiven instance is shared
    # with other tables that may depend on them.
    op.drop_table("otp_codes")
    op.drop_table("resume_data")
    op.drop_index("idx_resume_user", table_name="resumes")
    op.drop_index("idx_resume_slug", table_name="resumes")
    op.drop_table("resumes")
    op.drop_table("users")
