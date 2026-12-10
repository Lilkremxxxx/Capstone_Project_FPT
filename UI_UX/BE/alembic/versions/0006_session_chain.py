"""Refresh sessions remember rotation and the real sign-in time.

replaced_at: set only when a refresh swaps the session for a new one (a replay later is token theft; any other
revocation, such as logout or a password change, is not). auth_time: when the user last proved who they are.

Revision ID: 0006_session_chain
Revises: 0005_graph_read
Create Date: 2026-12-10
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0006_session_chain"
down_revision: str | None = "0005_graph_read"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("refresh_sessions", sa.Column("replaced_at", sa.DateTime(timezone=True), nullable=True), schema="app")
    op.add_column("refresh_sessions", sa.Column("auth_time", sa.DateTime(timezone=True), nullable=True), schema="app")


def downgrade() -> None:
    op.drop_column("refresh_sessions", "auth_time", schema="app")
    op.drop_column("refresh_sessions", "replaced_at", schema="app")
