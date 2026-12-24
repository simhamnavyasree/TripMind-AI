
from datetime import date, timedelta
from math import isclose

from agents.orchestrator import OrchestratorAgent
from utils.travel_input import TravelInput


def main():

    print("\nSTARTING TRIPMIND AI COMPLETE WORKFLOW TEST")
    print("=" * 60)

    departure = date.today() + timedelta(days=5)
    returning = departure + timedelta(days=7)

    travel_request = TravelInput(
        starting_location="Bengaluru, India",
        destination="Tokyo, Japan",
        departure_date=departure,
        return_date=returning,
        travellers=2,
        budget=20000,
        currency="USD",
        interests=[
            "Technology",
            "Culture",
            "Local Food",
            "Photography"
        ],
        travel_style="Balanced",
        accommodation_preference="3-Star Hotel",
        special_requirements="Vegetarian food"
    )

    # -----------------------------------------
    # 1. Execute workflow
    # -----------------------------------------

    orchestrator = OrchestratorAgent()

    travel_plan = orchestrator.plan_trip(travel_request)

    assert isinstance(travel_plan, dict)

    print("\nWORKFLOW EXECUTION: PASSED")

    # -----------------------------------------
    # 2. Check travel profile
    # -----------------------------------------

    assert travel_plan["starting_location"] == "Bengaluru, India"
    assert travel_plan["destination"] == "Tokyo, Japan"
    assert travel_plan["travellers"] == 2
    assert travel_plan["currency"] == "USD"

    assert travel_plan["duration_days"] == 8
    assert travel_plan["nights"] == 7

    print("Travel profile validation: PASSED")

    # -----------------------------------------
    # 3. Check budget
    # -----------------------------------------

    budget_report = travel_plan["budget_report"]

    expenses = budget_report["estimated_expenses"]

    expected_categories = {
        "flights",
        "accommodation",
        "food",
        "transportation",
        "activities",
        "miscellaneous"
    }

    assert set(expenses.keys()) == expected_categories

    expected_total = sum(expenses.values())

    expected_remaining = (
        travel_plan["budget"] - expected_total
    )

    expected_status = (
        "Within budget"
        if expected_remaining >= 0
        else "Over budget"
    )

    assert isclose(
        budget_report["total_expenses"],
        expected_total,
        abs_tol=0.01
    )

    assert isclose(
        budget_report["remaining_budget"],
        expected_remaining,
        abs_tol=0.01
    )

    assert budget_report["budget_status"] == expected_status

    print("Budget expense breakdown: PASSED")
    print("Budget total calculation: PASSED")
    print("Remaining budget calculation: PASSED")
    print("Budget status calculation: PASSED")

    # -----------------------------------------
    # 4. Check research metadata
    # -----------------------------------------

    research_status = travel_plan["research_status"]

    assert isinstance(research_status, dict)

    for source in ["location", "wikipedia", "weather"]:
        assert source in research_status
        assert isinstance(research_status[source], bool)

    assert isinstance(travel_plan["research_data"], dict)

    print("Research metadata validation: PASSED")

    # -----------------------------------------
    # 5. Check agent outputs
    # -----------------------------------------

    assert isinstance(travel_plan["research"], str)
    assert travel_plan["research"].strip()

    assert isinstance(travel_plan["itinerary"], str)
    assert travel_plan["itinerary"].strip()

    assert isinstance(travel_plan["recommendations"], str)
    assert travel_plan["recommendations"].strip()

    print("Research Agent output: PASSED")
    print("Itinerary Agent output: PASSED")
    print("Recommendation Agent output: PASSED")

    # -----------------------------------------
    # 6. Check validation report
    # -----------------------------------------

    validation = travel_plan["validation_report"]

    assert isinstance(validation, dict)

    assert validation["validation_status"] in [
        "Passed",
        "Passed with warnings"
    ]

    assert validation["total_checks"] > 0
    assert validation["total_issues"] == 0

    print("Final validation report: PASSED")

    # -----------------------------------------
    # 7. Display summary
    # -----------------------------------------

    print("\n========== FINAL SUMMARY ==========")

    print("Destination:", travel_plan["destination"])
    print("Duration:", travel_plan["duration_days"], "days")
    print("Travellers:", travel_plan["travellers"])

    print(
        "Estimated Total:",
        f'{travel_plan["currency"]} {expected_total:,.2f}'
    )

    print(
        "Remaining Budget:",
        f'{travel_plan["currency"]} {expected_remaining:,.2f}'
    )

    print("Budget Status:", expected_status)

    print("\nExternal Research Status:")

    for source, success in research_status.items():
        print(
            source.title() + ":",
            "SUCCESS" if success else "UNAVAILABLE"
        )

    print("\nValidation Status:", validation["validation_status"])

    for warning in validation["warnings"]:
        print("WARNING:", warning)

    print("\nALL WORKFLOW TEST ASSERTIONS PASSED!")
    print("TRIPMIND AI COMPLETE WORKFLOW TEST COMPLETED!")


if __name__ == "__main__":
    main()
