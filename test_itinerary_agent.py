
from agents.itinerary_agent import ItineraryAgent


agent = ItineraryAgent()

result = agent.create_itinerary(
    destination="Paris",
    days=3,
    interests="Museums, photography and local food"
)

print("\n===== TRIPMIND AI ITINERARY =====\n")
print(result)
