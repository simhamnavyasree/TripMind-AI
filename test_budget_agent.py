
from agents.budget_agent import BudgetAgent


def main():

    print("\nTesting TripMind AI Budget Agent...\n")

    budget_agent = BudgetAgent()

    budget_report = budget_agent.estimate_budget(

        starting_location="Hyderabad, India",

        destination="London, United Kingdom",

        departure_date="2026-12-26",

        return_date="2027-01-02",

        days=8,

        travellers=1,

        budget=150000,

        currency="INR",

        accommodation_preference="4-Star Hotel"

    )

    print("\n========== BUDGET REPORT ==========\n")

    print("Destination:", budget_report["destination"])

    print("Duration:", budget_report["duration_days"], "Days")

    print("Travellers:", budget_report["travellers"])

    print("Currency:", budget_report["currency"])

    print("\n========== ESTIMATED EXPENSES ==========\n")

    for category, amount in budget_report["estimated_expenses"].items():

        print(
            f"{category.title()}: "
            f"{budget_report['currency']} {amount:,.2f}"
        )

    print("\n====================================")

    print(
        "Total Estimated Expenses:",
        f"{budget_report['currency']} "
        f"{budget_report['total_expenses']:,.2f}"
    )

    print(
        "User Budget:",
        f"{budget_report['currency']} "
        f"{budget_report['user_budget']:,.2f}"
    )

    print(
        "Remaining Budget:",
        f"{budget_report['currency']} "
        f"{budget_report['remaining_budget']:,.2f}"
    )

    print(
        "Budget Status:",
        budget_report["budget_status"]
    )

    print("\nEstimate Type:")

    print(budget_report["estimate_type"])

    print("\nBudget Agent Test Completed!")


if __name__ == "__main__":

    main()

