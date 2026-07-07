"""Business logic for the Property investing module."""

from __future__ import annotations

from datetime import date

from app.models.property_asset import Property, PropertyExpense
from app.repositories.property_repository import PropertyExpenseRepository, PropertyRepository
from app.services.activity_log_service import ActivityLogService


class PropertyService:
    """Coordinates property/expense CRUD and cash-flow calculations."""

    def __init__(
        self,
        property_repo: PropertyRepository | None = None,
        expense_repo: PropertyExpenseRepository | None = None,
        activity_log: ActivityLogService | None = None,
    ) -> None:
        self._properties = property_repo or PropertyRepository()
        self._expenses = expense_repo or PropertyExpenseRepository()
        self._activity = activity_log or ActivityLogService()

    def create_property(
        self,
        name: str,
        address: str = "",
        status: str = "Considering",
        purchase_price: float | None = None,
        current_value: float | None = None,
        monthly_rent_income: float | None = None,
        monthly_expenses: float | None = None,
        mortgage_balance: float | None = None,
        purchase_date: date | None = None,
        notes: str = "",
    ) -> Property:
        """Create a new property record."""
        if not name.strip():
            raise ValueError("Property name cannot be empty.")
        prop = Property(
            name=name.strip(),
            address=address.strip() or None,
            status=status,
            purchase_price=purchase_price,
            current_value=current_value,
            monthly_rent_income=monthly_rent_income,
            monthly_expenses=monthly_expenses,
            mortgage_balance=mortgage_balance,
            purchase_date=purchase_date,
            notes=notes.strip() or None,
        )
        created = self._properties.add(prop)
        self._activity.log(
            module="Property", action="create", summary=f"Added property '{created.name}'",
            entity_type="Property", entity_id=created.id,
        )
        return created

    def update_property(self, prop: Property) -> Property:
        """Persist changes to an existing property."""
        updated = self._properties.update(prop)
        self._activity.log(
            module="Property", action="update", summary=f"Updated property '{updated.name}'",
            entity_type="Property", entity_id=updated.id,
        )
        return updated

    def delete_property(self, property_id: int) -> bool:
        """Delete a property and its expenses (cascades)."""
        prop = self._properties.get_by_id(property_id)
        name = prop.name if prop else f"#{property_id}"
        deleted = self._properties.delete(property_id)
        if deleted:
            self._activity.log(
                module="Property", action="delete", summary=f"Deleted property '{name}'",
                entity_type="Property", entity_id=property_id,
            )
        return deleted

    def get_all_properties(self) -> list[Property]:
        """Every property in the system."""
        return list(self._properties.get_all())

    def get_property_with_expenses(self, property_id: int) -> Property | None:
        """Single property with its expenses eagerly loaded."""
        return self._properties.get_with_expenses(property_id)

    def add_expense(
        self, property_id: int, description: str, amount: float, incurred_on: date, category: str = ""
    ) -> PropertyExpense:
        """Log a one-off or recurring expense against a property."""
        expense = PropertyExpense(
            property_id=property_id,
            description=description.strip(),
            amount=amount,
            incurred_on=incurred_on,
            category=category.strip() or None,
        )
        created = self._expenses.add(expense)
        self._activity.log(
            module="Property",
            action="create",
            summary=f"Logged expense '${amount:,.2f}' for property #{property_id}",
            entity_type="PropertyExpense",
            entity_id=created.id,
        )
        return created

    def delete_expense(self, expense_id: int) -> bool:
        """Delete a single property expense."""
        return self._expenses.delete(expense_id)

    def get_portfolio_summary(self) -> dict[str, float]:
        """Aggregate value, equity, and monthly cash flow across all properties."""
        properties = self.get_all_properties()
        total_value = sum(float(p.current_value or 0) for p in properties)
        total_mortgage = sum(float(p.mortgage_balance or 0) for p in properties)
        total_cash_flow = sum(p.monthly_cash_flow for p in properties)
        return {
            "total_value": total_value,
            "total_equity": total_value - total_mortgage,
            "monthly_cash_flow": total_cash_flow,
        }
