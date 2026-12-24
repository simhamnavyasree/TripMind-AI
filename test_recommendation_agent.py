
from agents.recommendation_agent import RecommendationAgent


def main():

    print("\nTesting TripMind AI Recommendation Agent...\n")

    recommendation_agent = RecommendationAgent()

    recommendations = recommendation_agent.generate_recommendations(

        starting_location="Hyderabad, India",

        destination="London, United Kingdom",

        departure_date="2026-12-26",

        return_date="2027-01-02",

        travellers=1,

        budget=150000,

        currency="INR",

        interests=(
            "Photography, Local Food, Nightlife, "
            "Adventure, Shopping, Nature"
        ),

        travel_style="Budget-friendly",

        accommodation_preference="4-Star Hotel",

        special_requirements="Only chicken"

    )

    print("\n========== TRIPMIND AI RECOMMENDATIONS ==========\n")

    print(recommendations)

    print("\n================================================")

    print("\nRecommendation Agent Test Completed!")


if __name__ == "__main__":

    main()
