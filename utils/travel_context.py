
from typing import Any, Dict
from pydantic import BaseModel, Field


class TravelContext(BaseModel):

    # User Travel Profile

    starting_location: str
    destination: str

    departure_date: str
    return_date: str

    duration_days: int
    nights: int

    travellers: int

    budget: float
    currency: str

    interests: list[str] = Field(default_factory=list)

    travel_style: str
    accommodation_preference: str = "No Preference"

    special_requirements: str = "None"

    # Agent Outputs

    research: str = ""

    itinerary: str = ""

    recommendations: str = ""

    # Budget Information

    expense_breakdown: Dict[str, float] = Field(
        default_factory=dict
    )

    estimated_total_expenses: float = 0.0

    remaining_budget: float = 0.0

    budget_difference: float = 0.0

    budget_usage_percentage: float = 0.0

    budget_status: str = "Not calculated"

    # Additional Metadata

    errors: list[str] = Field(default_factory=list)

    def get_budget_summary(self) -> Dict[str, Any]:

        return {
            "user_budget": self.budget,
            "estimated_total_expenses": self.estimated_total_expenses,
            "remaining_budget": self.remaining_budget,
            "budget_difference": self.budget_difference,
            "budget_usage_percentage": self.budget_usage_percentage,
            "budget_status": self.budget_status,
            "currency": self.currency
        }
