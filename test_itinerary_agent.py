
from agents.itinerary_agent import ItineraryAgent


def main():

    print("\nTesting TripMind AI Itinerary Agent...\n")

    agent = ItineraryAgent()

    expense_breakdown = {
        "flights": 85000,
        "accommodation": 112000,
        "food": 35000,
        "transportation": 15000,
        "activities": 20000,
        "miscellaneous": 10000
    }

    result = agent.create_itinerary(
        starting_location="Hyderabad, India",
        destination="Paris, France",
        departure_date="2027-01-10",
        return_date="2027-01-13",
        days=4,
        travellers=1,
        budget=150000,
        currency="INR",
        interests="Museums, photography and local food",
        travel_style="Budget-friendly",
        accommodation_preference="3-Star Hotel",
        special_requirements="Only chicken",
        estimated_total_expenses=277000,
        remaining_budget=-127000,
        budget_status="Over budget",
        expense_breakdown=expense_breakdown
    )

    print("\n========== TRIPMIND AI ITINERARY ==========\n")
    print(result)
    print("\n===========================================\n")

    print("Itinerary Agent Test Completed!")


if __name__ == "__main__":
    main()

