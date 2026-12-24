
from datetime import date, timedelta

from tools.travel_research_tools import TravelResearchTools


def main():

    research_tools = TravelResearchTools()

    destinations = [
        "Tokyo, Japan",
        "Paris, France",
        "Singapore",
        "London, United Kingdom",
        "Sydney, Australia",
        "New York, USA",
        "Bengaluru, India"
    ]

    departure = date.today() + timedelta(days=2)
    returning = departure + timedelta(days=3)

    print("\nTRIPMIND AI GLOBAL DESTINATION TEST")
    print("=" * 60)

    successful_locations = 0
    successful_wikipedia = 0
    successful_weather = 0

    for destination in destinations:

        print(f"\nTESTING: {destination}")
        print("-" * 60)

        result = research_tools.research_destination(
            destination=destination,
            departure_date=departure.isoformat(),
            return_date=returning.isoformat()
        )

        assert isinstance(result, dict)

        required_keys = [
            "location_information",
            "destination_information",
            "weather_information",
            "research_status"
        ]

        for key in required_keys:
            assert key in result, f"Missing result key: {key}"

        location = result["location_information"]
        wikipedia = result["destination_information"]
        weather = result["weather_information"]
        status = result["research_status"]

        assert isinstance(location.get("success"), bool)
        assert isinstance(wikipedia.get("success"), bool)
        assert isinstance(weather.get("success"), bool)
        assert isinstance(status, dict)

        # LOCATION TEST

        if location["success"]:

            successful_locations += 1

            assert location.get("name")
            assert location.get("country")
            assert isinstance(location.get("latitude"), (int, float))
            assert isinstance(location.get("longitude"), (int, float))

            print(
                "LOCATION: SUCCESS -",
                location["name"],
                location["country"]
            )

        else:

            print(
                "LOCATION: UNAVAILABLE -",
                location.get("message")
            )

        # WIKIPEDIA TEST

        if wikipedia["success"]:

            successful_wikipedia += 1

            assert wikipedia.get("title")
            assert wikipedia.get("summary")
            assert wikipedia.get("article_url")

            print(
                "WIKIPEDIA: SUCCESS -",
                wikipedia["title"]
            )

        else:

            print(
                "WIKIPEDIA: UNAVAILABLE -",
                wikipedia.get("message")
            )

        # WEATHER TEST

        if weather["success"]:

            successful_weather += 1

            assert weather.get("timezone")
            assert isinstance(weather.get("daily_forecast"), list)

            print(
                "WEATHER: SUCCESS -",
                weather["timezone"]
            )

        else:

            print(
                "WEATHER: UNAVAILABLE -",
                weather.get("message")
            )

    # INVALID DESTINATION TEST

    print("\nTESTING INVALID DESTINATION")
    print("-" * 60)

    invalid_result = research_tools.research_destination(
        destination="ThisIsNotARealPlaceXYZ123",
        departure_date=departure.isoformat(),
        return_date=returning.isoformat()
    )

    assert isinstance(invalid_result, dict)

    assert (
        invalid_result["location_information"]["success"]
        is False
    )

    print("Invalid destination handled correctly.")

    # FINAL TEST SUMMARY

    print("\n========== TEST SUMMARY ==========")

    print("Destinations tested:", len(destinations))
    print("Location successes:", successful_locations)
    print("Wikipedia successes:", successful_wikipedia)
    print("Weather successes:", successful_weather)

    print("\nAll response-structure and error-handling assertions passed.")
    print("External source availability is reported separately.")

    print("\nGLOBAL DESTINATION TEST COMPLETED!")


if __name__ == "__main__":
    main()
