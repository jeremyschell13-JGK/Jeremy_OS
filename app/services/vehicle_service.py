"""Business logic for the Vehicles module."""

from __future__ import annotations

from datetime import date

from app.models.vehicle import Vehicle, VehicleMaintenanceLog
from app.repositories.vehicle_repository import VehicleMaintenanceRepository, VehicleRepository
from app.services.activity_log_service import ActivityLogService


class VehicleService:
    """Coordinates vehicle and maintenance-log CRUD with activity logging."""

    def __init__(
        self,
        vehicle_repo: VehicleRepository | None = None,
        maintenance_repo: VehicleMaintenanceRepository | None = None,
        activity_log: ActivityLogService | None = None,
    ) -> None:
        self._vehicles = vehicle_repo or VehicleRepository()
        self._maintenance = maintenance_repo or VehicleMaintenanceRepository()
        self._activity = activity_log or ActivityLogService()

    def create_vehicle(
        self,
        name: str,
        make: str = "",
        model: str = "",
        year: int | None = None,
        vin: str = "",
        license_plate: str = "",
        current_mileage: int | None = None,
    ) -> Vehicle:
        """Create a new vehicle record."""
        if not name.strip():
            raise ValueError("Vehicle name cannot be empty.")
        vehicle = Vehicle(
            name=name.strip(),
            make=make.strip() or None,
            model=model.strip() or None,
            year=year,
            vin=vin.strip() or None,
            license_plate=license_plate.strip() or None,
            current_mileage=current_mileage,
        )
        created = self._vehicles.add(vehicle)
        self._activity.log(
            module="Vehicles", action="create", summary=f"Added vehicle '{created.name}'",
            entity_type="Vehicle", entity_id=created.id,
        )
        return created

    def update_vehicle(self, vehicle: Vehicle) -> Vehicle:
        """Persist changes to an existing vehicle."""
        updated = self._vehicles.update(vehicle)
        self._activity.log(
            module="Vehicles", action="update", summary=f"Updated vehicle '{updated.name}'",
            entity_type="Vehicle", entity_id=updated.id,
        )
        return updated

    def delete_vehicle(self, vehicle_id: int) -> bool:
        """Delete a vehicle and its maintenance logs (cascades)."""
        vehicle = self._vehicles.get_by_id(vehicle_id)
        name = vehicle.name if vehicle else f"#{vehicle_id}"
        deleted = self._vehicles.delete(vehicle_id)
        if deleted:
            self._activity.log(
                module="Vehicles", action="delete", summary=f"Deleted vehicle '{name}'",
                entity_type="Vehicle", entity_id=vehicle_id,
            )
        return deleted

    def get_active_vehicles(self) -> list[Vehicle]:
        """All non-archived vehicles."""
        return self._vehicles.get_active()

    def get_vehicle_with_logs(self, vehicle_id: int) -> Vehicle | None:
        """Single vehicle with maintenance logs eagerly loaded."""
        return self._vehicles.get_with_logs(vehicle_id)

    def log_maintenance(
        self,
        vehicle_id: int,
        maintenance_type: str,
        service_date: date,
        mileage_at_service: int | None = None,
        cost: float | None = None,
        notes: str = "",
        next_due_date: date | None = None,
        next_due_mileage: int | None = None,
    ) -> VehicleMaintenanceLog:
        """Record a maintenance/service event for a vehicle."""
        log = VehicleMaintenanceLog(
            vehicle_id=vehicle_id,
            maintenance_type=maintenance_type,
            service_date=service_date,
            mileage_at_service=mileage_at_service,
            cost=cost,
            notes=notes.strip() or None,
            next_due_date=next_due_date,
            next_due_mileage=next_due_mileage,
        )
        created = self._maintenance.add(log)

        vehicle = self._vehicles.get_by_id(vehicle_id)
        if vehicle is not None and mileage_at_service and (
            vehicle.current_mileage is None or mileage_at_service > vehicle.current_mileage
        ):
            vehicle.current_mileage = mileage_at_service
            self._vehicles.update(vehicle)

        self._activity.log(
            module="Vehicles",
            action="create",
            summary=f"Logged {maintenance_type.lower()} for vehicle #{vehicle_id}",
            entity_type="VehicleMaintenanceLog",
            entity_id=created.id,
        )
        return created

    def delete_maintenance_log(self, log_id: int) -> bool:
        """Delete a single maintenance log entry."""
        return self._maintenance.delete(log_id)

    def get_maintenance_for_vehicle(self, vehicle_id: int) -> list[VehicleMaintenanceLog]:
        """All maintenance logs for a vehicle, most recent first."""
        return self._maintenance.get_by_vehicle(vehicle_id)

    def get_upcoming_maintenance(self) -> list[VehicleMaintenanceLog]:
        """All logs with a next-due date set, soonest first."""
        return self._maintenance.get_upcoming()
