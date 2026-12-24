
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from agents.travel_research_agent import TravelResearchAgent
from agents.itinerary_agent import ItineraryAgent
from agents.budget_agent import BudgetAgent
from agents.recommendation_agent import RecommendationAgent
from agents.travel_validation_agent import TravelValidationAgent

from utils.travel_input import TravelInput
from utils.travel_context import TravelContext


class TripMindState(TypedDict, total=False):
    context: TravelContext
    budget_report: dict[str, Any]
    travel_plan: dict[str, Any]
    research_data: dict[str, Any]
    research_status: dict[str, bool]


class OrchestratorAgent:

    def __init__(self):

        self.research_agent = TravelResearchAgent()
        self.itinerary_agent = ItineraryAgent()
        self.budget_agent = BudgetAgent()
        self.recommendation_agent = RecommendationAgent()
        self.validation_agent = TravelValidationAgent()

        self.workflow = self.build_workflow()

    # -----------------------------------------
    # 1. BUDGET NODE
    # -----------------------------------------

    def budget_node(self, state: TripMindState):

        print("1. Estimating travel budget...")

        context = state["context"]

        try:

            budget_report = self.budget_agent.estimate_budget(
                starting_location=context.starting_location,
                destination=context.destination,
                departure_date=context.departure_date,
                return_date=context.return_date,
                days=context.duration_days,
                travellers=context.travellers,
                budget=context.budget,
                currency=context.currency,
                accommodation_preference=context.accommodation_preference
            )

            context.expense_breakdown = budget_report["estimated_expenses"]
            context.estimated_total_expenses = budget_report["total_expenses"]

            context.remaining_budget = (
                context.budget - context.estimated_total_expenses
            )

            context.budget_difference = abs(context.remaining_budget)

            context.budget_status = (
                "Within budget"
                if context.remaining_budget >= 0
                else "Over budget"
            )

            context.budget_usage_percentage = round(
                context.estimated_total_expenses / context.budget * 100,
                2
            )

            return {
                "context": context,
                "budget_report": budget_report
            }

        except Exception as error:

            raise RuntimeError(
                f"Budget Agent failed. Trip planning cannot continue "
                f"without a valid budget estimate: {error}"
            ) from error

    # -----------------------------------------
    # 2. RESEARCH NODE
    # -----------------------------------------

    def research_node(self, state: TripMindState):

        print("2. Researching destination...")

        context = state["context"]

        result = self.research_agent.research_destination(
            starting_location=context.starting_location,
            destination=context.destination,
            departure_date=context.departure_date,
            return_date=context.return_date,
            travellers=context.travellers,
            budget=context.budget,
            currency=context.currency,
            interests=", ".join(context.interests),
            travel_style=context.travel_style,
            accommodation_preference=context.accommodation_preference,
            special_requirements=context.special_requirements,
            estimated_total_expenses=context.estimated_total_expenses,
            remaining_budget=context.remaining_budget,
            budget_status=context.budget_status,
            expense_breakdown=context.expense_breakdown
        )

        context.research = result["report"]

        return {
            "context": context,
            "research_data": result["research_data"],
            "research_status": result["source_status"]
        }

    # -----------------------------------------
    # 3. ITINERARY NODE
    # -----------------------------------------

    def itinerary_node(self, state: TripMindState):

        print("3. Creating personalized itinerary...")

        context = state["context"]

        try:

            context.itinerary = self.itinerary_agent.create_itinerary(
                starting_location=context.starting_location,
                destination=context.destination,
                departure_date=context.departure_date,
                return_date=context.return_date,
                days=context.duration_days,
                travellers=context.travellers,
                budget=context.budget,
                currency=context.currency,
                interests=", ".join(context.interests),
                travel_style=context.travel_style,
                accommodation_preference=context.accommodation_preference,
                special_requirements=context.special_requirements,
                estimated_total_expenses=context.estimated_total_expenses,
                remaining_budget=context.remaining_budget,
                budget_status=context.budget_status,
                expense_breakdown=context.expense_breakdown
            )

            if not context.itinerary or not context.itinerary.strip():
                raise ValueError("Itinerary Agent returned an empty response.")

        except Exception as error:

            context.itinerary = ""
            context.errors.append(f"Itinerary Agent: {error}")

        return {"context": context}

    # -----------------------------------------
    # 4. RECOMMENDATION NODE
    # -----------------------------------------

    def recommendation_node(self, state: TripMindState):

        print("4. Generating travel recommendations...")

        context = state["context"]

        try:

            context.recommendations = (
                self.recommendation_agent.generate_recommendations(
                    destination=context.destination,
                    starting_location=context.starting_location,
                    departure_date=context.departure_date,
                    return_date=context.return_date,
                    travellers=context.travellers,
                    budget=context.budget,
                    currency=context.currency,
                    interests=", ".join(context.interests),
                    travel_style=context.travel_style,
                    accommodation_preference=context.accommodation_preference,
                    special_requirements=context.special_requirements,
                    estimated_total_expenses=context.estimated_total_expenses,
                    remaining_budget=context.remaining_budget,
                    budget_status=context.budget_status,
                    expense_breakdown=context.expense_breakdown
                )
            )

            if (
                not context.recommendations
                or not context.recommendations.strip()
            ):
                raise ValueError(
                    "Recommendation Agent returned an empty response."
                )

        except Exception as error:

            context.recommendations = ""
            context.errors.append(f"Recommendation Agent: {error}")

        return {"context": context}

    # -----------------------------------------
    # 5. COMPILE FINAL PLAN
    # -----------------------------------------

    def compile_plan_node(self, state: TripMindState):

        print("5. Compiling final travel plan...")

        context = state["context"]
        budget_report = dict(state["budget_report"])

        budget_assessment = context.get_budget_summary()

        budget_assessment.update({
            "budget_difference": context.budget_difference,
            "budget_usage_percentage": context.budget_usage_percentage
        })

        budget_report.update(budget_assessment)

        travel_plan = {
            "starting_location": context.starting_location,
            "destination": context.destination,
            "departure_date": context.departure_date,
            "return_date": context.return_date,
            "duration_days": context.duration_days,
            "nights": context.nights,
            "travellers": context.travellers,
            "budget": context.budget,
            "currency": context.currency,
            "interests": context.interests,
            "travel_style": context.travel_style,
            "accommodation_preference": context.accommodation_preference,
            "special_requirements": context.special_requirements,
            "research": context.research,
            "research_status": state.get("research_status", {}),
            "research_data": state.get("research_data", {}),
            "itinerary": context.itinerary,
            "budget_report": budget_report,
            "budget_assessment": budget_assessment,
            "recommendations": context.recommendations,
            "errors": context.errors
        }

        return {"travel_plan": travel_plan}

    # -----------------------------------------
    # 6. VALIDATION NODE
    # -----------------------------------------

    def validation_node(self, state: TripMindState):

        print("6. Validating complete travel plan...")

        travel_plan = state["travel_plan"]

        validation_report = self.validation_agent.validate_trip(
            travel_plan
        )

        travel_plan["validation_report"] = validation_report

        print(
            "\nValidation Status:",
            validation_report["validation_status"]
        )

        for issue in validation_report["issues"]:
            print("ISSUE:", issue)

        for warning in validation_report["warnings"]:
            print("WARNING:", warning)

        return {"travel_plan": travel_plan}

    # -----------------------------------------
    # 7. BUILD LANGGRAPH WORKFLOW
    # -----------------------------------------

    def build_workflow(self):

        graph = StateGraph(TripMindState)

        graph.add_node("budget", self.budget_node)
        graph.add_node("research", self.research_node)
        graph.add_node("itinerary", self.itinerary_node)
        graph.add_node("recommendations", self.recommendation_node)
        graph.add_node("compile_plan", self.compile_plan_node)
        graph.add_node("validation", self.validation_node)

        graph.add_edge(START, "budget")
        graph.add_edge("budget", "research")
        graph.add_edge("research", "itinerary")
        graph.add_edge("itinerary", "recommendations")
        graph.add_edge("recommendations", "compile_plan")
        graph.add_edge("compile_plan", "validation")
        graph.add_edge("validation", END)

        return graph.compile()

    # -----------------------------------------
    # 8. MAIN TRIP PLANNING FUNCTION
    # -----------------------------------------

    def plan_trip(self, travel_request: TravelInput):

        print("\nStarting TripMind AI Global Travel Planner...")
        print("Coordinating agents using LangGraph...\n")

        context = TravelContext(
            starting_location=travel_request.starting_location,
            destination=travel_request.destination,
            departure_date=travel_request.departure_date.isoformat(),
            return_date=travel_request.return_date.isoformat(),
            duration_days=travel_request.duration_days,
            nights=travel_request.nights,
            travellers=travel_request.travellers,
            budget=travel_request.budget,
            currency=travel_request.currency,
            interests=travel_request.interests,
            travel_style=travel_request.travel_style,
            accommodation_preference=(
                travel_request.accommodation_preference or "No Preference"
            ),
            special_requirements=(
                travel_request.special_requirements or "None"
            )
        )

        initial_state: TripMindState = {
            "context": context,
            "budget_report": {},
            "travel_plan": {},
            "research_data": {},
            "research_status": {}
        }

        final_state = self.workflow.invoke(initial_state)

        print("\nTripMind AI planning workflow completed.")

        return final_state["travel_plan"]


