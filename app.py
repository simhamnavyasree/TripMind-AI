
import streamlit as st
import json

from datetime import date, timedelta

from agents.orchestrator import OrchestratorAgent
from utils.travel_input import TravelInput


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="TripMind AI | Global Travel Planner",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =====================================================
# 2. CUSTOM STYLING
# =====================================================

st.markdown("""
<style>
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

.hero {
    padding: 35px;
    border-radius: 18px;
    background: linear-gradient(120deg, #172554, #1D4ED8);
    color: white;
    margin-bottom: 25px;
}

.hero-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 17px;
    color: #DBEAFE;
    margin-bottom: 15px;
}

.hero-description {
    font-size: 15px;
    color: #FFFFFF;
}

.section-description {
    color: #64748B;
    font-size: 15px;
    margin-top: -10px;
}

div.stButton > button,
div.stFormSubmitButton > button {
    border-radius: 10px;
    min-height: 45px;
    font-weight: 600;
}

div[data-testid="stMetric"] {
    background: rgba(100, 116, 139, 0.07);
    padding: 16px;
    border-radius: 12px;
}

div[data-testid="stTabs"] button {
    font-weight: 600;
}

.footer-container {
    text-align: center;
    color: #64748B;
    padding: 20px;
    border-radius: 12px;
    background: rgba(100, 116, 139, 0.07);
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. SESSION STATE
# =====================================================

if "travel_plan" not in st.session_state:
    st.session_state.travel_plan = None


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def format_money(currency, amount):
    return f"{currency} {amount:,.2f}"


def display_source_status(source_status):

    source_names = {
        "location": "Location",
        "wikipedia": "Destination Research",
        "weather": "Weather"
    }

    columns = st.columns(3)

    for index, (source, label) in enumerate(source_names.items()):

        with columns[index]:

            if source_status.get(source, False):
                st.success(f"✓ {label}")
            else:
                st.warning(f"Unavailable: {label}")


def display_validation(validation):

    validation_status = validation.get(
        "validation_status",
        "Not available"
    )

    if validation_status == "Passed":
        st.success("✓ " + validation_status)

    elif validation_status == "Passed with warnings":
        st.warning("⚠ " + validation_status)

    else:
        st.error("✕ " + validation_status)

    issues = validation.get("issues", [])
    warnings = validation.get("warnings", [])

    if issues:

        st.markdown("#### Validation Issues")

        for issue in issues:
            st.error(issue)

    if warnings:

        st.markdown("#### Important Warnings")

        for warning in warnings:
            st.warning(warning)

    if not issues and not warnings:
        st.success("No validation issues or warnings found.")


# =====================================================
# 5. APPLICATION HEADER
# =====================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">🌍 TripMind AI</div>
        <div class="hero-subtitle">
            Your Intelligent Global Travel Planning Assistant
        </div>
        <div class="hero-description">
            Plan smarter journeys with AI-powered research,
            personalized itineraries and intelligent budget estimation.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 6. TRAVEL INPUT FORM
# =====================================================

st.header("✈️ Plan Your Journey")

st.markdown(
    '<p class="section-description">'
    'Tell us about your trip. Our AI agents will create a '
    'personalized travel plan.'
    '</p>',
    unsafe_allow_html=True
)

with st.form("travel_form"):

    # JOURNEY DETAILS

    st.subheader("📍 Journey Details")

    col1, col2 = st.columns(2)

    with col1:

        starting_location = st.text_input(
            "Starting Location",
            placeholder="Example: Bengaluru, India"
        )

    with col2:

        destination = st.text_input(
            "Destination",
            placeholder="Example: Tokyo, Japan"
        )

    st.divider()

    # TRAVEL DATES

    st.subheader("📅 Travel Dates")

    col3, col4 = st.columns(2)

    with col3:

        departure_date = st.date_input(
            "Departure Date",
            value=date.today() + timedelta(days=7),
            min_value=date.today()
        )

    with col4:

        return_date = st.date_input(
            "Return Date",
            value=date.today() + timedelta(days=14),
            min_value=date.today()
        )

    st.divider()

    # BUDGET DETAILS

    st.subheader("💰 Budget Details")

    col5, col6, col7 = st.columns(3)

    with col5:

        travellers = st.number_input(
            "Number of Travellers",
            min_value=1,
            max_value=50,
            value=1,
            step=1
        )

    with col6:

        budget = st.number_input(
            "Total Travel Budget",
            min_value=1.0,
            value=50000.0,
            step=1000.0
        )

    with col7:

        currency = st.selectbox(
            "Currency",
            ["INR", "USD", "EUR", "GBP", "JPY", "AUD", "CAD"]
        )

    st.divider()

    # TRAVEL PREFERENCES

    st.subheader("❤️ Travel Preferences")

    interests = st.multiselect(
        "What are you interested in?",
        [
            "Adventure",
            "Culture",
            "History",
            "Photography",
            "Shopping",
            "Technology",
            "Nature",
            "Local Food",
            "Beaches",
            "Nightlife"
        ],
        default=["Culture", "Local Food"]
    )

    col8, col9 = st.columns(2)

    with col8:

        travel_style = st.selectbox(
            "Travel Style",
            [
                "Budget-friendly",
                "Balanced",
                "Luxury"
            ]
        )

    with col9:

        accommodation_preference = st.selectbox(
            "Accommodation Preference",
            [
                "Budget Hotel",
                "3-Star Hotel",
                "4-Star Hotel",
                "5-Star Hotel",
                "Hostel",
                "Resort",
                "No Preference"
            ]
        )

    special_requirements = st.text_area(
        "Special Requirements",
        placeholder=(
            "Example: Vegetarian food, wheelchair accessibility, "
            "family-friendly activities..."
        )
    )

    st.divider()

    submitted = st.form_submit_button(
        "🌍 Generate My Travel Plan",
        use_container_width=True,
        type="primary"
    )


# =====================================================
# 7. PROCESS TRAVEL REQUEST
# =====================================================

if submitted:

    st.session_state.travel_plan = None

    if not starting_location.strip():

        st.error("Please enter your starting location.")

    elif not destination.strip():

        st.error("Please enter your destination.")

    elif departure_date < date.today():

        st.error("Departure date cannot be in the past.")

    elif return_date <= departure_date:

        st.error("Return date must be after departure date.")

    else:

        try:

            travel_request = TravelInput(
                starting_location=starting_location.strip(),
                destination=destination.strip(),
                departure_date=departure_date,
                return_date=return_date,
                travellers=int(travellers),
                budget=float(budget),
                currency=currency,
                interests=interests,
                travel_style=travel_style,
                accommodation_preference=accommodation_preference,
                special_requirements=special_requirements.strip()
            )

            st.divider()

            st.header("🤖 TripMind AI at Work")

            with st.spinner(
                "Our AI agents are researching and preparing your trip..."
            ):

                orchestrator = OrchestratorAgent()

                travel_plan = orchestrator.plan_trip(
                    travel_request
                )

            st.session_state.travel_plan = travel_plan

            st.success(
                "🎉 Your personalized travel plan is ready!"
            )

        except Exception as error:

            st.error(
                f"Trip planning failed: {str(error)}"
            )

            st.info(
                "Check the VS Code terminal for technical details "
                "and verify your API configuration."
            )


# =====================================================
# 8. DISPLAY GENERATED TRAVEL PLAN
# =====================================================

travel_plan = st.session_state.travel_plan

if travel_plan:

    st.divider()

    st.header("🌍 Your Travel Overview")

    profile_col1, profile_col2, profile_col3 = st.columns(3)

    profile_col1.metric(
        "Destination",
        travel_plan.get("destination", "Not available")
    )

    profile_col2.metric(
        "Travellers",
        travel_plan.get("travellers", 0)
    )

    profile_col3.metric(
        "Duration",
        f'{travel_plan.get("duration_days", 0)} Days'
    )

    st.markdown("#### Your Journey")

    st.write(
        f'**{travel_plan.get("starting_location", "")}** '
        f'→ **{travel_plan.get("destination", "")}**'
    )

    st.write(
        f'**Travel Dates:** '
        f'{travel_plan.get("departure_date", "")} '
        f'to {travel_plan.get("return_date", "")}'
    )

    st.write(
        f'**Travel Style:** '
        f'{travel_plan.get("travel_style", "")}'
    )

    st.write(
        f'**Accommodation:** '
        f'{travel_plan.get("accommodation_preference", "")}'
    )

    st.write(
        f'**Interests:** '
        f'{", ".join(travel_plan.get("interests", [])) or "Not specified"}'
    )

    st.write(
        f'**Special Requirements:** '
        f'{travel_plan.get("special_requirements") or "None"}'
    )

    st.divider()

    # =================================================
    # 9. BUDGET OVERVIEW
    # =================================================

    st.header("💰 Smart Budget Overview")

    budget_report = travel_plan.get("budget_report", {})

    currency_code = budget_report.get(
        "currency",
        travel_plan.get("currency", "USD")
    )

    budget_col1, budget_col2, budget_col3 = st.columns(3)

    budget_col1.metric(
        "Your Budget",
        format_money(
            currency_code,
            travel_plan.get("budget", 0)
        )
    )

    budget_col2.metric(
        "Estimated Expenses",
        format_money(
            currency_code,
            budget_report.get("total_expenses", 0)
        )
    )

    budget_col3.metric(
        "Remaining Budget",
        format_money(
            currency_code,
            budget_report.get("remaining_budget", 0)
        )
    )

    usage = budget_report.get(
        "budget_usage_percentage",
        0
    )

    st.markdown(f"**Budget Usage: {usage:.2f}%**")

    st.progress(
        min(max(usage / 100, 0.0), 1.0)
    )

    budget_status = budget_report.get(
        "budget_status",
        "Not available"
    )

    if budget_status == "Within budget":

        st.success("✓ Estimated expenses are within your budget.")

    else:

        st.warning(
            "Estimated expenses exceed your original budget. "
            "Consider reducing costs before making travel decisions."
        )

    st.caption(
        budget_report.get(
            "estimate_type",
            "AI-generated approximate estimate; not verified live pricing."
        )
    )

    st.info(
        "Budget figures are estimates, not live flight, hotel or booking quotes."
    )

    st.divider()

    # =================================================
    # 10. EXTERNAL RESEARCH STATUS
    # =================================================

    st.header("🔍 External Research Status")

    source_status = travel_plan.get("research_status", {})

    if source_status:

        display_source_status(source_status)

    else:

        st.info("External research status is not available.")

    st.divider()

    # =================================================
    # 11. AI AGENT OUTPUT TABS
    # =================================================

    st.header("🧠 Your AI-Generated Travel Plan")

    research_tab, itinerary_tab, budget_tab, recommendation_tab, validation_tab = st.tabs(
        [
            "🔍 Research",
            "🗓️ Itinerary",
            "💰 Budget",
            "⭐ Recommendations",
            "✅ Validation"
        ]
    )

    with research_tab:

        st.subheader("Destination Research")

        st.markdown(
            travel_plan.get(
                "research",
                "Research information is unavailable."
            )
        )

    with itinerary_tab:

        st.subheader("Personalized Travel Itinerary")

        st.markdown(
            travel_plan.get(
                "itinerary",
                "Itinerary information is unavailable."
            )
        )

    with budget_tab:

        st.subheader("Detailed Expense Breakdown")

        expenses = budget_report.get(
            "estimated_expenses",
            {}
        )

        if expenses:

            for category, amount in expenses.items():

                st.write(
                    f'**{category.replace("_", " ").title()}:** '
                    f'{format_money(currency_code, amount)}'
                )

        else:

            st.info("Expense breakdown is unavailable.")

        st.divider()

        st.write(
            f'**Total Expenses:** '
            f'{format_money(currency_code, budget_report.get("total_expenses", 0))}'
        )

        st.write(
            f'**Budget Difference:** '
            f'{format_money(currency_code, budget_report.get("budget_difference", 0))}'
        )

        st.write(
            f'**Remaining Budget:** '
            f'{format_money(currency_code, budget_report.get("remaining_budget", 0))}'
        )

    with recommendation_tab:

        st.subheader("Personalized Recommendations")

        st.markdown(
            travel_plan.get(
                "recommendations",
                "Recommendations are unavailable."
            )
        )

    with validation_tab:

        st.subheader("Travel Plan Validation")

        validation = travel_plan.get(
            "validation_report",
            {}
        )

        if validation:

            display_validation(validation)

        else:

            st.warning("Validation report is unavailable.")

    # =================================================
    # 12. DOWNLOAD TRAVEL PLAN
    # =================================================

    st.divider()

    st.header("📥 Export Your Travel Plan")

    downloadable_plan = json.dumps(
        travel_plan,
        indent=4,
        ensure_ascii=False,
        default=str
    )

    st.download_button(
        label="⬇️ Download Complete Travel Plan",
        data=downloadable_plan,
        file_name="TripMind_AI_Travel_Plan.json",
        mime="application/json",
        use_container_width=True
    )

    st.success(
        "Thank you for planning with TripMind AI! 🌍"
    )

    st.divider()

    if st.button(
        "➕ Plan Another Trip",
        use_container_width=True
    ):

        st.session_state.travel_plan = None
        st.rerun()


# =====================================================
# 13. FOOTER
# =====================================================

st.markdown(
    """
    <div class="footer-container">
        <strong>🌍 TripMind AI</strong>
        <br>
        Intelligent Multi-Agent Global Travel Planning
    </div>
    """,
    unsafe_allow_html=True
)


