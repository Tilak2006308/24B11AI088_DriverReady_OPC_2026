"""Day 03: model an inventory product with validation."""
from dataclasses import dataclass


@dataclass
class InventoryItem:
    name: str
    category: str
    quantity: int
    unit: str
    unit_price: float
    reorder_level: int
    supplier: str

    def validate(self):
        self.name = self.name.strip()
        self.unit = self.unit.strip()
        if not self.name or not self.unit:
            raise ValueError("Product name and unit are required.")
        if self.quantity < 0 or self.reorder_level < 0 or self.unit_price < 0:
            raise ValueError("Quantity, reorder level, and price cannot be negative.")

    @property
    def status(self):
        if self.quantity == 0:
            return "out of stock"
        return "low stock" if self.quantity <= self.reorder_level else "healthy"


if __name__ == "__main__":
    rice = InventoryItem("Rice", "Grocery", 18, "kg", 55, 20, "FreshFarm Traders")
    rice.validate()
    print(f"{rice.name}: {rice.quantity} {rice.unit}, {rice.status}")
    try:
        InventoryItem("Sugar", "Grocery", -1, "kg", 44, 10, "GreenBasket").validate()
    except ValueError as error:
        print("Rejected invalid product:", error)
