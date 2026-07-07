"""Vehicle and vehicle maintenance log models."""

from __future__ import annotations

from datetime import date
from typing import Optional

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

MAINTENANCE_TYPES = (
    "Oil Change",
    "Tire Rotation",
    "Brake Service",
    "Inspection",
    "Registration",
    "Repair",
    "Battery",
    "Fluids",
    "Other",
)


class Vehicle(Base, IntPKMixin, TimestampMixin):
    """A vehicle owned or maintained by the user."""

    __tablename__ = "vehicles"

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    make: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    vin: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    license_plate: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    current_mileage: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_archived: Mapped[bool] = mapped_column(default=False, nullable=False)

    maintenance_logs: Mapped[list["VehicleMaintenanceLog"]] = relationship(
        "VehicleMaintenanceLog", back_populates="vehicle", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Vehicle id={self.id} name={self.name!r}>"


class VehicleMaintenanceLog(Base, IntPKMixin, TimestampMixin):
    """A single maintenance/service event for a vehicle."""

    __tablename__ = "vehicle_maintenance_logs"

    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False)
    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="maintenance_logs")

    maintenance_type: Mapped[str] = mapped_column(String(50), default="Other", nullable=False)
    service_date: Mapped[date] = mapped_column(Date, nullable=False)
    mileage_at_service: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cost: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    next_due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    next_due_mileage: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<VehicleMaintenanceLog id={self.id} type={self.maintenance_type!r}>"
