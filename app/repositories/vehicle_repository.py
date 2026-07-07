"""Repositories for Vehicles and their maintenance logs."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.vehicle import Vehicle, VehicleMaintenanceLog
from app.repositories.base_repository import BaseRepository


class VehicleRepository(BaseRepository[Vehicle]):
    """Data access for Vehicle rows."""

    def __init__(self) -> None:
        super().__init__(Vehicle)

    def get_active(self) -> list[Vehicle]:
        """All non-archived vehicles."""
        session = self._session()
        try:
            stmt = select(Vehicle).where(Vehicle.is_archived.is_(False))
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_with_logs(self, vehicle_id: int) -> Vehicle | None:
        """Fetch a single vehicle with its maintenance logs eagerly loaded."""
        session = self._session()
        try:
            stmt = (
                select(Vehicle)
                .where(Vehicle.id == vehicle_id)
                .options(selectinload(Vehicle.maintenance_logs))
            )
            return session.scalars(stmt).first()
        finally:
            session.close()


class VehicleMaintenanceRepository(BaseRepository[VehicleMaintenanceLog]):
    """Data access for VehicleMaintenanceLog rows."""

    def __init__(self) -> None:
        super().__init__(VehicleMaintenanceLog)

    def get_by_vehicle(self, vehicle_id: int) -> list[VehicleMaintenanceLog]:
        """All maintenance logs for a vehicle, most recent service first."""
        session = self._session()
        try:
            stmt = (
                select(VehicleMaintenanceLog)
                .where(VehicleMaintenanceLog.vehicle_id == vehicle_id)
                .order_by(VehicleMaintenanceLog.service_date.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_upcoming(self) -> list[VehicleMaintenanceLog]:
        """All logs that have a next_due_date set, soonest first."""
        session = self._session()
        try:
            stmt = (
                select(VehicleMaintenanceLog)
                .where(VehicleMaintenanceLog.next_due_date.is_not(None))
                .order_by(VehicleMaintenanceLog.next_due_date.asc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
