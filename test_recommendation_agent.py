
from agents.recommendation_agent import RecommendationAgent


def main():

    print("\nTesting TripMind AI Recommendation Agent...\n")

    recommendation_agent = RecommendationAgent()

    expense_breakdown = {
        "flights": 85000,
        "accommodation": 112000,
        "food": 35000,
        "transportation": 15000,
        "activities": 20000,
        "miscellaneous": 10000
    }

    recommendations = recommendation_agent.generate_recommendations(

        starting_location="Hyderabad, India",

        destination="London, United Kingdom",

        departure_date="2027-01-10",

        return_date="2027-01-17",

        travellers=1,

        budget=150000,

        currency="INR",

        interests=(
            "Photography, Local Food, Nightlife, "
            "Adventure, Shopping, Nature"
        ),

        travel_style="Budget-friendly",

        accommodation_preference="3-Star Hotel",

        special_requirements="Only chicken",

        estimated_total_expenses=277000,

        remaining_budget=-127000,

        budget_status="Over budget",

        expense_breakdown=expense_breakdown
    )

    print("\n========== TRIPMIND AI RECOMMENDATIONS ==========\n")

    print(recommendations)

    print("\n================================================")

    print("\nRecommendation Agent Test Completed!")


if __name__ == "__main__":

    main()
