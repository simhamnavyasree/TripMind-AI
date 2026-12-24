
from datetime import date, timedelta
from tools.travel_research_tools import TravelResearchTools


def test_weather_integration():

    research = TravelResearchTools()

    # Select dates within the next 16 days
    departure_date = date.today() + timedelta(days=2)
    return_date = departure_date + timedelta(days=3)

    destination = "Paris"

    print("\n" + "=" * 55)
    print("TRIPMIND AI - WEATHER INTEGRATION TEST")
    print("=" * 55)

    print(f"\nDestination: {destination}")
    print(f"Departure: {departure_date}")
    print(f"Return: {return_date}")

    print("\nRetrieving destination information...")

    result = research.research_destination(
        destination=destination,
        departure_date=departure_date.isoformat(),
        return_date=return_date.isoformat()
    )

    print("\n" + "-" * 55)
    print("LOCATION INFORMATION")
    print("-" * 55)

    location = result.get("location_information", {})

    if location.get("success"):
        print("Status: SUCCESS")
        print("City:", location.get("name"))
        print("Country:", location.get("country"))
        print("Latitude:", location.get("latitude"))
        print("Longitude:", location.get("longitude"))
    else:
        print("Status: FAILED")
        print(location.get("message", "Location unavailable"))

    print("\n" + "-" * 55)
    print("WEATHER INFORMATION")
    print("-" * 55)

    weather = result.get("weather_information", {})

    if weather.get("success"):
        print("Status: SUCCESS")
        print("Timezone:", weather.get("timezone"))
        print("\nDaily Forecast:")

        forecast = weather.get("daily_forecast", {})

        for key, value in forecast.items():
            print(f"{key}: {value}")

    else:
        print("Status: UNAVAILABLE")
        print(weather.get("message", "Weather information unavailable"))

    print("\n" + "=" * 55)
    print("WEATHER INTEGRATION TEST COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    test_weather_integration()
