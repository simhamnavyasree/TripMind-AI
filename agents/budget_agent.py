
from services.llm_service import get_gemini_model
import json
import re
import math


class BudgetAgent:

    CATEGORIES = [
        "flights",
        "accommodation",
        "food",
        "transportation",
        "activities",
        "miscellaneous"
    ]

    def __init__(self):
        self.llm = get_gemini_model()

    def estimate_budget(
        self,
        starting_location,
        destination,
        departure_date,
        return_date,
        days,
        travellers,
        budget,
        currency,
        accommodation_preference
    ):

        if (
            isinstance(budget, bool)
            or not isinstance(budget, (int, float))
            or not math.isfinite(budget)
            or budget <= 0
        ):
            raise ValueError("Budget must be a positive finite number.")

        prompt = f"""
        You are TripMind AI's Global Travel Budget Agent.

        Estimate total travel expenses for destinations worldwide.

        USER TRAVEL PROFILE

        Starting Location: {starting_location}
        Destination: {destination}
        Departure Date: {departure_date}
        Return Date: {return_date}
        Calendar Travel Days: {days}
        Number of Travellers: {travellers}
        Total User Budget: {budget} {currency}
        Accommodation Preference: {accommodation_preference}

        EXPENSE CATEGORIES

        Estimate expenses for all travellers combined:

        1. Round-trip flights.
        2. Accommodation for all overnight stays.
        3. Food.
        4. Local transportation.
        5. Sightseeing and activities.
        6. Miscellaneous expenses.

        IMPORTANT RULES

        - Support destinations worldwide.
        - Include round-trip travel from the starting location.
        - Consider accommodation preference and seasonal demand.
        - Use the requested currency: {currency}.
        - Do not invent live prices or exchange rates.
        - Do not claim estimates are verified prices.
        - Do not guarantee the trip fits the budget.
        - Never return negative expenses.
        - Return only valid JSON.
        - Do not include Markdown code fences.

        Use exactly this JSON structure:

        {{
            "flights": 0,
            "accommodation": 0,
            "food": 0,
            "transportation": 0,
            "activities": 0,
            "miscellaneous": 0
        }}
        """

        response = self.llm.invoke(prompt)

        # Extract response text

        if isinstance(response.content, str):
            response_text = response.content

        elif isinstance(response.content, list):
            response_text = "".join(
                item.get("text", "")
                for item in response.content
                if isinstance(item, dict)
                and item.get("type") == "text"
            )

        else:
            raise ValueError(
                "Budget Agent returned an unsupported response format."
            )

        # Remove Markdown code fences

        response_text = re.sub(
            r"```(?:json)?",
            "",
            response_text,
            flags=re.IGNORECASE
        ).strip()

        response_text = re.sub(
            r"```",
            "",
            response_text
        ).strip()

        # Parse JSON

        try:
            expenses = json.loads(response_text)

        except json.JSONDecodeError:
            raise ValueError(
                "Budget Agent returned invalid JSON. Please try again."
            )

        # Validate JSON structure

        if not isinstance(expenses, dict):
            raise ValueError(
                "Budget Agent must return a JSON object."
            )

        if set(expenses.keys()) != set(self.CATEGORIES):
            raise ValueError(
                "Budget Agent returned missing or unexpected expense categories."
            )

        # Validate individual expenses

        for category in self.CATEGORIES:

            value = expenses[category]

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < 0
            ):
                raise ValueError(
                    f"Invalid expense value for {category}."
                )

        # Calculate total expenses

        total_expenses = sum(
            expenses[category]
            for category in self.CATEGORIES
        )

        if not math.isfinite(total_expenses):
            raise ValueError(
                "Total estimated expenses exceed the supported numeric range."
            )

        # Calculate remaining budget

        remaining_budget = budget - total_expenses

        # Determine budget status

        if remaining_budget >= 0:
            budget_status = "Within budget"
        else:
            budget_status = "Over budget"

        # Return budget report

        return {
            "destination": destination,
            "duration_days": days,
            "travellers": travellers,
            "user_budget": budget,
            "currency": currency,
            "estimated_expenses": expenses,
            "total_expenses": total_expenses,
            "remaining_budget": remaining_budget,
            "budget_status": budget_status,
            "estimate_type": (
                "AI-generated approximate estimate. "
                "Not verified live pricing or a booking quote."
            )
        }
