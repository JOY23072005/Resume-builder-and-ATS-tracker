"""Add the resume accent colour.

Revision ID: 0002_accent
Revises: 0001_initial
Create Date: 2026-12-16

Existing resumes keep the original blue because the column ships with that
server default; the app treats a missing value the same way.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_accent"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "resumes",
        sa.Column(
            "accent",
            sa.String(length=20),
            nullable=True,
            server_default=sa.text("'blue'"),
        ),
    )


def downgrade() -> None:
    op.drop_column("resumes", "accent")
