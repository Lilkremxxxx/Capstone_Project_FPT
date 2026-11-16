"""Add ops:read permission and grant to teammate, co_admin, admin roles.

Revision ID: 0004_ops_read
Revises: 0003_mlops
Create Date: 2026-11-16
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004_ops_read"
down_revision: str | None = "0003_mlops"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO app.permissions (id, code, description)
        VALUES
            (gen_random_uuid(), 'ops:read', 'Read internal team views: MLOps, data, pipeline, validation')
        ON CONFLICT (code) DO NOTHING;
        """
    )
    op.execute(
        """
        INSERT INTO app.role_permissions (id, role_id, permission_id)
        SELECT gen_random_uuid(), r.id, p.id
        FROM app.roles r
        JOIN app.permissions p ON p.code = 'ops:read'
        WHERE r.slug IN ('teammate', 'co_admin', 'admin')
        ON CONFLICT DO NOTHING;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM app.role_permissions
        WHERE permission_id IN (
            SELECT id FROM app.permissions WHERE code = 'ops:read'
        );
        """
    )
    op.execute(
        """
        DELETE FROM app.permissions
        WHERE code = 'ops:read';
        """
    )
