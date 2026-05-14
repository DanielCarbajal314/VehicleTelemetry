"""

Revision ID: b5c1079219a5
Revises: 30711ef40ed0
Create Date: 2026-05-13 13:18:10.214038

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = 'b5c1079219a5'
down_revision: Union[str, Sequence[str], None] = '30711ef40ed0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    zone_enum = sa.Enum(
        'INBOUND_DOCK_A', 'INBOUND_DOCK_B', 'RECEIVING_STAGING',
        'AISLE_A', 'AISLE_B', 'AISLE_C',
        'HIGH_BAY_1', 'HIGH_BAY_2', 'BULK_STORAGE',
        'PICK_ZONE_1', 'PICK_ZONE_2', 'PACK_STATION', 'SORT_BELT',
        'OUTBOUND_DOCK_A', 'OUTBOUND_DOCK_B', 'SHIPPING_STAGING',
        'CHARGING_BAY_1', 'CHARGING_BAY_2', 'CHARGING_BAY_3',
        'MAINTENANCE_BAY',
        name='zone',
    )
    zone_enum.create(op.get_bind(), checkfirst=True)
    op.alter_column(
        'vehicle_telemetry', 'zone_entered',
        existing_type=sa.VARCHAR(length=128),
        type_=zone_enum,
        existing_nullable=True,
        postgresql_using='zone_entered::zone',
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        'vehicle_telemetry', 'zone_entered',
        existing_type=sa.Enum('INBOUND_DOCK_A', 'INBOUND_DOCK_B', 'RECEIVING_STAGING',
                              'AISLE_A', 'AISLE_B', 'AISLE_C',
                              'HIGH_BAY_1', 'HIGH_BAY_2', 'BULK_STORAGE',
                              'PICK_ZONE_1', 'PICK_ZONE_2', 'PACK_STATION', 'SORT_BELT',
                              'OUTBOUND_DOCK_A', 'OUTBOUND_DOCK_B', 'SHIPPING_STAGING',
                              'CHARGING_BAY_1', 'CHARGING_BAY_2', 'CHARGING_BAY_3',
                              'MAINTENANCE_BAY', name='zone'),
        type_=sa.VARCHAR(length=128),
        existing_nullable=True,
        postgresql_using='zone_entered::varchar',
    )
    sa.Enum(name='zone').drop(op.get_bind(), checkfirst=True)
