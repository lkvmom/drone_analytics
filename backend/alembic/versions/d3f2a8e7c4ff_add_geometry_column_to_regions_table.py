# alembic/versions/d3f2a8e7c4ff_add_geometry_column_to_regions_table.py
"""Add geometry column to regions table

Revision ID: d3f2a8e7c4ff
Revises: c379f42eaf78
Create Date: 2024-06-05 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
# Импортируем тип Geometry из geoalchemy2
from geoalchemy2 import Geometry

# revision identifiers, used by Alembic.
revision = 'd3f2a8e7c4ff'
down_revision = 'c379f42eaf78' # Убедись, что это правильный ID предыдущей миграции
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Добавляем колонку geometry в таблицу regions
    op.add_column('regions', sa.Column('geometry',
                                       Geometry(
                                           geometry_type='MULTIPOLYGON',
                                           srid=4326,
                                           # spatial_index=True # GiST индекс будет создан отдельно, если нужно
                                       ),
                                       nullable=True)) # Позволим NULL при первом добавлении

    # Создаём GiST индекс для ускорения запросов ST_Contains и других пространственных операций
    # op.create_index('idx_regions_geometry', 'regions', ['geometry'], unique=False, postgresql_using='gist')


def downgrade() -> None:
    # Удаляем индекс
    op.drop_index('idx_regions_geometry', table_name='regions')
    # Удаляем колонку geometry из таблицы regions
    op.drop_column('regions', 'geometry')
