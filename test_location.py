
from tools.travel_research_tools import TravelResearchTools

research = TravelResearchTools()

destinations = [
    "Kerala",
    "Goa",
    "Karnataka",
    "Paris",
    "Tokyo",
    "London",
    "Singapore"
]

for destination in destinations:

    print("\n" + "=" * 45)
    print("TESTING:", destination)
    print("=" * 45)

    result = research.get_location(destination)

    if result["success"]:

        print("Location:", result["name"])
        print("Country:", result["country"])
        print("Region:", result["region"])
        print("Latitude:", result["latitude"])
        print("Longitude:", result["longitude"])
        print("Timezone:", result["timezone"])

    else:

        print("FAILED:", result["message"])
