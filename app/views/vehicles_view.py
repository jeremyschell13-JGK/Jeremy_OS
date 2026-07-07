"""Vehicles module — fleet overview and maintenance history logging."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import Theme
from app.models.vehicle import MAINTENANCE_TYPES
from app.services.vehicle_service import VehicleService
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog


class VehiclesView(ctk.CTkScrollableFrame):
    """Grid of vehicle cards, each with an expandable maintenance history."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = VehicleService()
        self.grid_columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the whole Vehicles screen from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Vehicles", "+ New Vehicle", self._open_create_vehicle_dialog).grid(
            row=0, column=0, sticky="ew"
        )

        vehicles = self.service.get_active_vehicles()
        if not vehicles:
            empty = ctk.CTkLabel(
                self, text="No vehicles yet. Add one to start tracking maintenance.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 13),
            )
            empty.grid(row=1, column=0, sticky="w", pady=20)
            return

        for i, vehicle in enumerate(vehicles, start=1):
            self._build_vehicle_card(vehicle, i)

    def _build_vehicle_card(self, vehicle, row: int) -> None:
        card = Card(self)
        card.grid(row=row, column=0, sticky="ew", pady=8)
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 4))
        top_row.grid_columnconfigure(0, weight=1)

        details = " ".join(str(x) for x in (vehicle.year, vehicle.make, vehicle.model) if x)
        title = ctk.CTkLabel(
            top_row, text=vehicle.name, font=(Theme.FONT_FAMILY, 16, "bold"),
            text_color=Theme.TEXT_PRIMARY, anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        button_row = ctk.CTkFrame(top_row, fg_color="transparent")
        button_row.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            button_row, text="Log Service", width=100, height=28, fg_color=Theme.ACCENT,
            hover_color=Theme.ACCENT_HOVER, font=(Theme.FONT_FAMILY, 11),
            command=lambda v=vehicle: self._open_log_maintenance_dialog(v),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            button_row, text="Edit", width=56, height=28, fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda v=vehicle: self._open_edit_vehicle_dialog(v),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            button_row, text="Delete", width=64, height=28, fg_color=Theme.DANGER,
            hover_color="#c93f43", font=(Theme.FONT_FAMILY, 11),
            command=lambda v=vehicle: self._confirm_delete_vehicle(v),
        ).pack(side="left", padx=4)

        meta_bits = [details] if details else []
        if vehicle.license_plate:
            meta_bits.append(f"Plate: {vehicle.license_plate}")
        if vehicle.current_mileage is not None:
            meta_bits.append(f"{vehicle.current_mileage:,} mi")
        if meta_bits:
            ctk.CTkLabel(
                card, text="  ·  ".join(meta_bits), font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.TEXT_MUTED, anchor="w",
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 8))

        logs = self.service.get_maintenance_for_vehicle(vehicle.id)
        if not logs:
            ctk.CTkLabel(
                card, text="No maintenance logged yet.", font=(Theme.FONT_FAMILY, 12),
                text_color=Theme.TEXT_MUTED, anchor="w",
            ).grid(row=2, column=0, sticky="w", padx=18, pady=(0, 16))
            return

        log_frame = ctk.CTkFrame(card, fg_color=Theme.BG_INPUT, corner_radius=Theme.CORNER_RADIUS_SM)
        log_frame.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 16))
        log_frame.grid_columnconfigure(0, weight=1)

        for i, log in enumerate(logs[:5]):
            line = ctk.CTkFrame(log_frame, fg_color="transparent")
            line.grid(row=i, column=0, sticky="ew", padx=14, pady=6)
            line.grid_columnconfigure(0, weight=1)

            text = f"{log.maintenance_type} — {log.service_date.strftime('%b %d, %Y')}"
            if log.mileage_at_service:
                text += f" @ {log.mileage_at_service:,} mi"
            ctk.CTkLabel(
                line, text=text, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_PRIMARY, anchor="w"
            ).grid(row=0, column=0, sticky="w")

            if log.cost:
                ctk.CTkLabel(
                    line, text=f"${float(log.cost):,.2f}", font=(Theme.FONT_FAMILY, 12, "bold"),
                    text_color=Theme.WARNING,
                ).grid(row=0, column=1, sticky="e")

    def _confirm_delete_vehicle(self, vehicle) -> None:
        ConfirmDialog(
            self, title="Delete Vehicle",
            message=f"Delete '{vehicle.name}' and all its maintenance logs? This cannot be undone.",
            on_confirm=lambda: self._delete_vehicle(vehicle.id),
        )

    def _delete_vehicle(self, vehicle_id: int) -> None:
        self.service.delete_vehicle(vehicle_id)
        self.refresh()

    def _open_create_vehicle_dialog(self) -> None:
        dialog = FormDialog(self, title="New Vehicle", height=560)
        name_entry = dialog.labeled_entry(0, "Name", placeholder="e.g. Work Truck")
        make_entry = dialog.labeled_entry(1, "Make", placeholder="e.g. Ford")
        model_entry = dialog.labeled_entry(2, "Model", placeholder="e.g. F-150")
        year_entry = dialog.labeled_entry(3, "Year", placeholder="2022")
        plate_entry = dialog.labeled_entry(4, "License Plate (optional)")
        mileage_entry = dialog.labeled_entry(5, "Current Mileage (optional)", placeholder="45000")

        def _save() -> None:
            try:
                year = int(year_entry.get().strip()) if year_entry.get().strip() else None
                mileage = int(mileage_entry.get().strip()) if mileage_entry.get().strip() else None
                self.service.create_vehicle(
                    name=name_entry.get(), make=make_entry.get(), model=model_entry.get(),
                    year=year, license_plate=plate_entry.get(), current_mileage=mileage,
                )
            except ValueError:
                name_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Add Vehicle")

    def _open_edit_vehicle_dialog(self, vehicle) -> None:
        dialog = FormDialog(self, title="Edit Vehicle", height=560)
        name_entry = dialog.labeled_entry(0, "Name", initial=vehicle.name)
        make_entry = dialog.labeled_entry(1, "Make", initial=vehicle.make or "")
        model_entry = dialog.labeled_entry(2, "Model", initial=vehicle.model or "")
        year_entry = dialog.labeled_entry(3, "Year", initial=str(vehicle.year or ""))
        plate_entry = dialog.labeled_entry(4, "License Plate", initial=vehicle.license_plate or "")
        mileage_entry = dialog.labeled_entry(5, "Current Mileage", initial=str(vehicle.current_mileage or ""))

        def _save() -> None:
            vehicle.name = name_entry.get().strip() or vehicle.name
            vehicle.make = make_entry.get().strip() or None
            vehicle.model = model_entry.get().strip() or None
            vehicle.license_plate = plate_entry.get().strip() or None
            try:
                vehicle.year = int(year_entry.get().strip()) if year_entry.get().strip() else None
                vehicle.current_mileage = (
                    int(mileage_entry.get().strip()) if mileage_entry.get().strip() else None
                )
            except ValueError:
                pass
            self.service.update_vehicle(vehicle)
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Save Changes")

    def _open_log_maintenance_dialog(self, vehicle) -> None:
        dialog = FormDialog(self, title=f"Log Service — {vehicle.name}", height=620)
        type_menu = dialog.labeled_optionmenu(0, "Maintenance Type", list(MAINTENANCE_TYPES), initial="Oil Change")
        date_entry = dialog.labeled_entry(1, "Service Date (YYYY-MM-DD)", initial=datetime.now().strftime("%Y-%m-%d"))
        mileage_entry = dialog.labeled_entry(2, "Mileage at Service (optional)")
        cost_entry = dialog.labeled_entry(3, "Cost (optional)", placeholder="0.00")
        next_due_entry = dialog.labeled_entry(4, "Next Due Date (optional, YYYY-MM-DD)")
        notes_box = dialog.labeled_textbox(5, "Notes", height=70)

        def _save() -> None:
            try:
                service_date = datetime.strptime(date_entry.get().strip(), "%Y-%m-%d").date()
            except ValueError:
                date_entry.configure(border_color=Theme.DANGER)
                return
            mileage = int(mileage_entry.get().strip()) if mileage_entry.get().strip() else None
            cost = float(cost_entry.get().strip()) if cost_entry.get().strip() else None
            next_due = None
            if next_due_entry.get().strip():
                try:
                    next_due = datetime.strptime(next_due_entry.get().strip(), "%Y-%m-%d").date()
                except ValueError:
                    next_due = None
            self.service.log_maintenance(
                vehicle_id=vehicle.id, maintenance_type=type_menu.get(), service_date=service_date,
                mileage_at_service=mileage, cost=cost, notes=notes_box.get("1.0", "end").strip(),
                next_due_date=next_due,
            )
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Log Service")
