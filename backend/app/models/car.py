from datetime import datetime

from sqlalchemy import String, Integer, Boolean, UniqueConstraint, Index, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False, server_default="carsensor")
    source_id: Mapped[str] = mapped_column(String(100), nullable=False)
    brand: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    color: Mapped[str] = mapped_column(String(50), nullable=False)
    brand_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model_en: Mapped[str | None] = mapped_column(String(200), nullable=True)
    color_en: Mapped[str | None] = mapped_column(String(50), nullable=True)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")
    last_seen_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        UniqueConstraint("source", "source_id", name="uq_source_source_id"),
        Index("ix_cars_brand", "brand"),
        Index("ix_cars_year", "year"),
        Index("ix_cars_price", "price"),
        Index("ix_cars_is_active", "is_active"),
        Index("ix_cars_url", "url"),
        Index("ix_cars_brand_en", "brand_en"),
        Index("ix_cars_model_en", "model_en"),
    )

    def __repr__(self) -> str:
        return f"<Car {self.brand} {self.model} ({self.year}) ¥{self.price:,}>"
