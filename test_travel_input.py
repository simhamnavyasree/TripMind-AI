
from pydantic import ValidationError
from utils.travel_input import TravelInput


def main():

    print("\nTesting TripMind AI Travel Input Model...\n")

    # ==========================================
    # TEST 1: VALID TRAVEL INPUT
    # ==========================================

    print("TEST 1: Valid Travel Input")

    travel_request = TravelInput(

        starting_location=" Bengaluru, India ",

        destination="Tokyo, Japan",

        departure_date="2027-03-10",

        return_date="2027-03-17",

        travellers=2,

        budget=2000,

        currency="usd",

        interests=[
            "Technology",
            "Culture",
            "Photography",
            "Technology"
        ],

        travel_style="Balanced",

        accommodation_preference="3-Star Hotel",

        special_requirements="Vegetarian food"

    )

    print("Starting Location:", travel_request.starting_location)

    print("Destination:", travel_request.destination)

    print("Currency:", travel_request.currency)

    print("Travellers:", travel_request.travellers)

    print("Interests:", travel_request.interests)

    print("Duration:", travel_request.duration_days, "Days")

    print("Nights:", travel_request.nights)


    # ==========================================
    # TEST 2: INVALID DATE RANGE
    # ==========================================

    print("\nTEST 2: Invalid Date Range")

    try:

        TravelInput(
            starting_location="Bengaluru",
            destination="Tokyo",
            departure_date="2027-03-17",
            return_date="2027-03-10",
            travellers=1,
            budget=2000,
            currency="USD"
        )

    except ValidationError as error:

        print("Invalid date correctly rejected.")


    # ==========================================
    # TEST 3: INVALID CURRENCY
    # ==========================================

    print("\nTEST 3: Invalid Currency")

    try:

        TravelInput(
            starting_location="Bengaluru",
            destination="Tokyo",
            departure_date="2027-03-10",
            return_date="2027-03-17",
            travellers=1,
            budget=2000,
            currency="US"
        )

    except ValidationError:

        print("Invalid currency correctly rejected.")


    # ==========================================
    # TEST 4: INVALID TRAVELLER COUNT
    # ==========================================

    print("\nTEST 4: Invalid Traveller Count")

    try:

        TravelInput(
            starting_location="Bengaluru",
            destination="Tokyo",
            departure_date="2027-03-10",
            return_date="2027-03-17",
            travellers=0,
            budget=2000,
            currency="USD"
        )

    except ValidationError:

        print("Invalid traveller count correctly rejected.")


    print("\n========================================")

    print("All Travel Input Tests Completed!")

    print("========================================")


if __name__ == "__main__":

    main()
