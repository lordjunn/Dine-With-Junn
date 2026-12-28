from typing import Dict, List, Optional
from dataclasses import dataclass, field

@dataclass
class EtcExpenseItem:
    label: str
    amount: float
    day: Optional[int] = None
    note: str = ""

@dataclass
class Expenses:
    rental: float = 0.0
    rental_label: str = "Rental"
    adulting_items: List[EtcExpenseItem] = field(default_factory=list)
    utilities: float = 0.0
    utilities_label: str = "Utilities"
    utilities_note: str = ""
    petrol: float = 0.0
    petrol_note: str = ""
    category_items: Dict[str, List[EtcExpenseItem]] = field(default_factory=dict)

    @property
    def etc(self) -> List[EtcExpenseItem]:
        return self.category_items.get("etc", [])

    @property
    def work_claims(self) -> List[EtcExpenseItem]:
        return self.category_items.get("work_claims", [])

    @property
    def has_items(self) -> bool:
        return (
            bool(self.adulting_items)
            or any(self.category_items.values())
            or self.rental > 0
            or self.utilities > 0
            or self.petrol > 0
        )

@dataclass
class ArchiveMetadata:
    era: str = "Unknown grounds"
    teaser: str = ""
    image: str = ""

@dataclass
class OutroMetadata:
    title: str = ""
    image: str = ""
    prose: str = ""

@dataclass
class MealItem:
    dish_name: str
    restaurant: str
    price_str: str = ""
    price: float = 0.0
    meal_type: str = "Lunch"  # Lunch, Dinner, Breakfast, etc.
    image: str = ""
    description: str = ""
    items: List[str] = field(default_factory=list)  # itemized ingredients/details

@dataclass
class DayEntry:
    date_str: str  # YYYY-MM-DD
    day_of_week: str  # e.g. Wednesday
    meals: List[MealItem] = field(default_factory=list)

@dataclass
class MonthData:
    year: int
    month: int
    slug: str  # e.g. 2026-07
    title: str = ""
    nom_nom_days: Optional[int] = None
    reasons: List[str] = field(default_factory=list)
    intro_text: str = ""
    archive: ArchiveMetadata = field(default_factory=ArchiveMetadata)
    outro: OutroMetadata = field(default_factory=OutroMetadata)
    expenses: Expenses = field(default_factory=Expenses)
    days: List[DayEntry] = field(default_factory=list)

    @property
    def nom_nom_days_str(self) -> str:
        if self.nom_nom_days is None or self.nom_nom_days <= 0:
            return ""
        unit = "day" if self.nom_nom_days == 1 else "days"
        return f"{self.nom_nom_days} {unit}"

    @property
    def month_year(self) -> str:
        import calendar
        return f"{calendar.month_name[self.month]} {self.year}"

@dataclass
class MonthAnalytics:
    purely_food_expenses: float = 0.0
    breakfast_total: float = 0.0
    breakfast_count: int = 0
    breakfast_average: float = 0.0
    lunch_total: float = 0.0
    lunch_count: int = 0
    lunch_average: float = 0.0
    dinner_total: float = 0.0
    dinner_count: int = 0
    dinner_average: float = 0.0
    average_cost_per_day: float = 0.0
    etc_expenses_total: float = 0.0
    work_claims_total: float = 0.0
    expense_category_totals: Dict[str, float] = field(default_factory=dict)
    personal_expense_category_totals: Dict[str, float] = field(default_factory=dict)
    total_cash_damage: float = 0.0
    
    # Chart.js visualization datasets
    chart_labels: List[str] = field(default_factory=list)
    chart_full_labels: List[str] = field(default_factory=list)
    chart_date_ids: List[str] = field(default_factory=list)
    chart_daily_costs: List[float] = field(default_factory=list)
    chart_breakfast_costs: List[float] = field(default_factory=list)
    chart_lunch_costs: List[float] = field(default_factory=list)
    chart_dinner_costs: List[float] = field(default_factory=list)
