"""Add graph:read permission (relation graph page) and grant it to every role, normal viewers included.

The graph shows published relations between the 48 stocks; it was behind ops:read with the DB explorer.
The DB explorer, predictions/ground truth, MLOps and pipeline stay behind ops:read.

Revision ID: 0005_graph_read
Revises: 0004_ops_read
Create Date: 2026-12-10
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005_graph_read"
down_revision: str | None = "0004_ops_read"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO app.permissions (id, code, description)
        VALUES (gen_random_uuid(), 'graph:read', 'Read the relation graph page')
        ON CONFLICT (code) DO NOTHING;
        """
    )
    op.execute(
        """
        INSERT INTO app.role_permissions (id, role_id, permission_id)
        SELECT gen_random_uuid(), r.id, p.id
        FROM app.roles r
        JOIN app.permissions p ON p.code = 'graph:read'
        WHERE r.slug IN ('normal', 'teammate', 'co_admin', 'admin')
        ON CONFLICT DO NOTHING;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM app.role_permissions
        WHERE permission_id IN (SELECT id FROM app.permissions WHERE code = 'graph:read');
        """
    )
    op.execute("DELETE FROM app.permissions WHERE code = 'graph:read';")
