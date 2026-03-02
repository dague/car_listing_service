"""add brand_en, model_en, color_en columns with backfill

Revision ID: a1b2c3d4e5f6
Revises: 6bfe35f150e0
Create Date: 2026-03-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = "6bfe35f150e0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("cars", sa.Column("brand_en", sa.String(100), nullable=True))
    op.add_column("cars", sa.Column("model_en", sa.String(200), nullable=True))
    op.add_column("cars", sa.Column("color_en", sa.String(50), nullable=True))
    op.create_index("ix_cars_brand_en", "cars", ["brand_en"])
    op.create_index("ix_cars_model_en", "cars", ["model_en"])

    _backfill()


def _backfill() -> None:
    """Заполнить EN-колонки для существующих записей."""
    from app.scraper.translations import (
        translate_brand, translate_color, translate_model,
    )

    conn = op.get_bind()
    cars = sa.table(
        "cars",
        sa.column("id", sa.Integer),
        sa.column("brand", sa.String),
        sa.column("model", sa.String),
        sa.column("color", sa.String),
        sa.column("brand_en", sa.String),
        sa.column("model_en", sa.String),
        sa.column("color_en", sa.String),
    )

    rows = conn.execute(
        sa.select(cars.c.id, cars.c.brand, cars.c.model, cars.c.color)
    ).fetchall()

    for row in rows:
        brand_en = translate_brand(row.brand)
        model_en = translate_model(row.model)
        color_en = translate_color(row.color)

        conn.execute(
            cars.update()
            .where(cars.c.id == row.id)
            .values(brand_en=brand_en, model_en=model_en, color_en=color_en)
        )


def downgrade() -> None:
    op.drop_index("ix_cars_model_en", table_name="cars")
    op.drop_index("ix_cars_brand_en", table_name="cars")
    op.drop_column("cars", "color_en")
    op.drop_column("cars", "model_en")
    op.drop_column("cars", "brand_en")
