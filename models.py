class BudgetExceededError(Exception):
    """Custom exception raised when an expense exceeds the category budget."""
    def __init__(self, category, limit, current_total):
        self.category = category
        self.limit = limit
        self.current_total = current_total
        super().__init__(
            f"ALERT: '{category}' budget of ₹{limit:.2f} exceeded! Current spend: ₹{current_total:.2f}"
        )


class Transaction:
    """Base class demonstrating encapsulation and common attributes."""
    def __init__(self, tx_id: str, date: str, category: str, amount: float, note: str = ""):
        self.__tx_id = tx_id          # Private attribute (Encapsulation)
        self.date = date
        self.category = category.strip().title()
        self.amount = float(amount)
        self.note = note

    @property
    def tx_id(self):
        return self.__tx_id

    def get_signed_amount(self) -> float:
        """Method to be overridden by child classes (Polymorphism)."""
        return self.amount

    def to_dict(self) -> dict:
        return {
            "tx_id": self.__tx_id,
            "date": self.date,
            "type": self.__class__.__name__,
            "category": self.category,
            "amount": self.amount,
            "note": self.note,
        }


class Expense(Transaction):
    """Child class representing money spent."""
    def get_signed_amount(self) -> float:
        return -abs(self.amount)


class Income(Transaction):
    """Child class representing money earned."""
    def get_signed_amount(self) -> float:
        return abs(self.amount)