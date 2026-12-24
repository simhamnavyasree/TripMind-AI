
import re
from math import isfinite
from datetime import date


class TravelValidationAgent:

    CATEGORIES = [
        "flights",
        "accommodation",
        "food",
        "transportation",
        "activities",
        "miscellaneous"
    ]

    @staticmethod
    def is_valid_number(value):

        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and isfinite(value)
        )

    @staticmethod
    def destination_is_present(text, destination):

        if not text or not destination:
            return False

        primary_place = destination.split(",")[0].strip()

        return bool(
            re.search(
                r"\b" + re.escape(primary_place) + r"\b",
                text,
                re.IGNORECASE
            )
        )

    @staticmethod
    def date_is_present(text, target_date):

        if not text or not target_date:
            return False

        try:
            target = date.fromisoformat(str(target_date))
        except (ValueError, TypeError):
            return False

        patterns = [
            rf"\b{target.year}-0?{target.month}-0?{target.day}\b",
            rf"\b{target.strftime('%B')}\s+0?{target.day}"
            rf"(?:st|nd|rd|th)?(?:,?\s+{target.year})?\b",
            rf"\b0?{target.day}\s+{target.strftime('%B')}"
            rf"(?:\s+{target.year})?\b"
        ]

        return any(
            re.search(pattern, text, re.IGNORECASE)
            for pattern in patterns
        )

    def find_budget_contradictions(self, text):

        if not text:
            return []

        sentences = re.split(
            r"(?<=[.!?])\s+|\n+",
            re.sub(r"[*_`]", "", text)
        )

        positive_patterns = [
            r"\b(?:trip|itinerary|travel plan|holiday|vacation)"
            r"\b.{0,70}\b(?:is|looks|seems|remains)\s+affordable\b",
            r"\b(?:trip|itinerary|travel plan)"
            r"\b.{0,70}\b(?:fits?|stays within|is within)"
            r"\s+(?:the\s+)?(?:original\s+)?budget\b",
            r"\byou can afford (?:this|the) "
            r"(?:trip|itinerary|travel plan)\b",
            r"\bbudget status\s*[:=-]\s*(?:within budget|affordable)\b"
        ]

        negation_patterns = [
            r"\bnot\b",
            r"\bnever\b",
            r"\bcannot\b",
            r"\bcan't\b",
            r"\bdoes not\b",
            r"\bdoesn't\b",
            r"\bover budget\b",
            r"\bexceeds?\b",
            r"\bshortfall\b",
            r"\binsufficient\b",
            r"\bnot sufficient\b"
        ]

        contradictions = []

        for sentence in sentences:

            positive = any(
                re.search(pattern, sentence, re.IGNORECASE)
                for pattern in positive_patterns
            )

            negated = any(
                re.search(pattern, sentence, re.IGNORECASE)
                for pattern in negation_patterns
            )

            if positive and not negated:
                contradictions.append(sentence.strip())

        return contradictions

    def validate_trip(self, travel_plan):

        issues = []
        warnings = []
        checks = []

        def check(message):
            checks.append(message)

        if not isinstance(travel_plan, dict):

            return {
                "validation_status": "Failed",
                "issues": ["Travel plan must be a dictionary."],
                "warnings": [],
                "checks_performed": [],
                "total_checks": 0,
                "total_issues": 1,
                "total_warnings": 0
            }

        # --------------------------------
        # 1. Travel profile
        # --------------------------------

        destination = str(
            travel_plan.get("destination", "")
        ).strip()

        starting_location = str(
            travel_plan.get("starting_location", "")
        ).strip()

        travellers = travel_plan.get("travellers")
        duration_days = travel_plan.get("duration_days")
        nights = travel_plan.get("nights")

        departure_date = travel_plan.get("departure_date")
        return_date = travel_plan.get("return_date")

        if not destination:
            issues.append("Destination is missing.")

        if not starting_location:
            issues.append("Starting location is missing.")

        if (
            not isinstance(travellers, int)
            or isinstance(travellers, bool)
            or travellers < 1
        ):
            issues.append("Invalid traveller count.")

        if (
            not isinstance(duration_days, int)
            or isinstance(duration_days, bool)
            or duration_days < 1
        ):
            issues.append("Invalid travel duration.")

        if (
            not isinstance(nights, int)
            or isinstance(nights, bool)
            or nights < 0
        ):
            issues.append("Invalid number of nights.")

        check("Travel profile validation")

        # --------------------------------
        # 2. Travel dates
        # --------------------------------

        try:

            departure = date.fromisoformat(str(departure_date))
            returning = date.fromisoformat(str(return_date))

            if returning <= departure:
                issues.append(
                    "Return date must be after departure date."
                )

            calculated_days = (returning - departure).days + 1
            calculated_nights = (returning - departure).days

            if duration_days != calculated_days:
                issues.append(
                    "Travel duration does not match travel dates."
                )

            if nights != calculated_nights:
                issues.append(
                    "Number of nights does not match travel dates."
                )

        except (ValueError, TypeError):
            issues.append("Travel dates are missing or invalid.")

        check("Travel date and duration validation")

        # --------------------------------
        # 3. Budget calculations
        # --------------------------------

        budget = travel_plan.get("budget")
        budget_report = travel_plan.get("budget_report")

        calculated_total = None
        calculated_remaining = None
        calculated_status = None

        if not isinstance(budget_report, dict):

            issues.append("Budget report is missing or invalid.")
            budget_report = {}

        if not self.is_valid_number(budget) or budget <= 0:

            issues.append("Invalid or missing travel budget.")

        expenses = budget_report.get("estimated_expenses")

        if not isinstance(expenses, dict):

            issues.append("Expense breakdown is missing or invalid.")

        elif set(expenses.keys()) != set(self.CATEGORIES):

            issues.append(
                "Expense breakdown contains missing or unexpected categories."
            )

        else:

            valid_expenses = True

            for category in self.CATEGORIES:

                value = expenses[category]

                if (
                    not self.is_valid_number(value)
                    or value < 0
                ):

                    issues.append(
                        f"Invalid expense value for {category}."
                    )

                    valid_expenses = False

            if valid_expenses and self.is_valid_number(budget):

                calculated_total = sum(expenses.values())

                if not isfinite(calculated_total):
                    issues.append("Expense total is not finite.")
                    calculated_total = None

                if calculated_total is not None:

                    calculated_remaining = budget - calculated_total

                    calculated_status = (
                        "Within budget"
                        if calculated_remaining >= 0
                        else "Over budget"
                    )

                    reported_total = budget_report.get("total_expenses")
                    reported_remaining = budget_report.get("remaining_budget")

                    if (
                        not self.is_valid_number(reported_total)
                        or abs(reported_total - calculated_total) > 0.01
                    ):
                        issues.append(
                            "Reported total does not match expense breakdown."
                        )

                    if (
                        not self.is_valid_number(reported_remaining)
                        or abs(reported_remaining - calculated_remaining) > 0.01
                    ):
                        issues.append(
                            "Remaining budget calculation is inconsistent."
                        )

                    if budget_report.get("budget_status") != calculated_status:
                        issues.append(
                            "Budget status does not match calculated expenses."
                        )

        check("Budget expense calculation and consistency")

        # --------------------------------
        # 4. Budget assessment
        # --------------------------------

        assessment = travel_plan.get("budget_assessment")

        if not isinstance(assessment, dict):

            issues.append("Budget assessment is missing or invalid.")

        elif calculated_total is not None:

            expected_values = {
                "user_budget": budget,
                "estimated_total_expenses": calculated_total,
                "remaining_budget": calculated_remaining,
                "budget_difference": abs(calculated_remaining)
            }

            for key, expected in expected_values.items():

                actual = assessment.get(key)

                if (
                    not self.is_valid_number(actual)
                    or abs(actual - expected) > 0.01
                ):
                    issues.append(
                        f"Budget assessment mismatch: {key}."
                    )

            if assessment.get("budget_status") != calculated_status:
                issues.append(
                    "Budget assessment status is inconsistent."
                )

            if assessment.get("currency") != travel_plan.get("currency"):
                issues.append(
                    "Budget assessment currency does not match travel profile."
                )

        check("Budget assessment consistency")

        # --------------------------------
        # 5. External research status
        # --------------------------------

        research_status = travel_plan.get("research_status", {})

        if not isinstance(research_status, dict):

            warnings.append(
                "Structured external research status is unavailable."
            )

        else:

            for source in ["location", "wikipedia", "weather"]:

                status = research_status.get(source)

                if status is True:
                    continue

                if status is False:

                    warnings.append(
                        f"{source.title()} information could not be retrieved."
                    )

                else:

                    warnings.append(
                        f"{source.title()} retrieval status is unknown."
                    )

        check("External research source-status validation")

        # --------------------------------
        # 6. Agent output availability
        # --------------------------------

        agent_outputs = {
            "Research Agent": travel_plan.get("research", ""),
            "Itinerary Agent": travel_plan.get("itinerary", ""),
            "Recommendation Agent": travel_plan.get("recommendations", "")
        }

        for agent_name, output in agent_outputs.items():

            if not isinstance(output, str) or not output.strip():

                issues.append(
                    f"{agent_name} returned an empty response."
                )

        check("Agent output availability")

        # --------------------------------
        # 7. Destination consistency
        # --------------------------------

        for agent_name, output in agent_outputs.items():

            if (
                isinstance(output, str)
                and output.strip()
                and destination
                and not self.destination_is_present(output, destination)
            ):

                warnings.append(
                    f"{agent_name} does not explicitly mention "
                    "the requested destination."
                )

        check("Destination consistency")

        # --------------------------------
        # 8. Date consistency
        # --------------------------------

        for agent_name, output in agent_outputs.items():

            if not isinstance(output, str) or not output.strip():
                continue

            if departure_date and return_date:

                departure_found = self.date_is_present(
                    output, departure_date
                )

                return_found = self.date_is_present(
                    output, return_date
                )

                if not departure_found or not return_found:

                    warnings.append(
                        f"{agent_name} does not clearly mention "
                        "both travel dates."
                    )

        check("Agent date consistency")

        # --------------------------------
        # 9. Special requirements
        # --------------------------------

        special_requirements = str(
            travel_plan.get("special_requirements", "")
        ).strip()

        if special_requirements and special_requirements.lower() != "none":

            requirement_words = [
                word.lower()
                for word in re.findall(
                    r"\b[a-zA-Z]{4,}\b",
                    special_requirements
                )
            ]

            for agent_name, output in agent_outputs.items():

                if not isinstance(output, str) or not output.strip():
                    continue

                if requirement_words and not any(
                    word in output.lower()
                    for word in requirement_words
                ):

                    warnings.append(
                        f"{agent_name} may not have addressed "
                        "the special requirements."
                    )

        check("Special requirements review")

        # --------------------------------
        # 10. Budget contradiction checks
        # --------------------------------

        if calculated_status == "Over budget":

            for agent_name, output in agent_outputs.items():

                if not isinstance(output, str):
                    continue

                for sentence in self.find_budget_contradictions(output):

                    issues.append(
                        f"{agent_name} makes a potentially misleading "
                        f"affordability claim: {sentence}"
                    )

            warnings.append(
                "The estimated trip cost exceeds the user's budget. "
                "The estimates are not verified live prices."
            )

        elif calculated_status == "Within budget":

            warnings.append(
                "Budget estimates are AI-generated and are not verified "
                "live prices or booking quotes."
            )

        check("Budget contradiction and affordability review")

        # --------------------------------
        # 11. Agent errors
        # --------------------------------

        agent_errors = travel_plan.get("errors", [])

        if isinstance(agent_errors, list):

            for error in agent_errors:
                warnings.append(
                    f"Agent execution warning: {error}"
                )

        check("Agent error review")

        # --------------------------------
        # 12. Required sections
        # --------------------------------

        required_sections = [
            "research",
            "itinerary",
            "budget_report",
            "recommendations",
            "research_status",
            "validation_report"
        ]

        # validation_report is created after this validator runs,
        # so it is intentionally excluded from this check.
        required_sections.remove("validation_report")

        for section in required_sections:

            if not travel_plan.get(section):
                issues.append(f"Missing required section: {section}")

        check("Required report sections")

        # --------------------------------
        # 13. Final result
        # --------------------------------

        if issues:
            status = "Failed"

        elif warnings:
            status = "Passed with warnings"

        else:
            status = "Passed"

        return {
            "validation_status": status,
            "issues": issues,
            "warnings": warnings,
            "checks_performed": checks,
            "total_checks": len(checks),
            "total_issues": len(issues),
            "total_warnings": len(warnings)
        }

