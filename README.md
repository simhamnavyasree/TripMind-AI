# 🌍 TripMind AI – Intelligent Global Travel Planner

An AI-powered global travel planning assistant that uses multiple specialized AI agents to research destinations, estimate travel budgets, generate personalized itineraries, and recommend travel experiences.
## 📸 Application Preview

![TripMind AI Home Page](screenshots/tripmind-home.png)
### Generated Travel Plan
![TripMind AI Travel Overview](screenshots/tripmind-overview.png)
### Detailed Itinerary
![TripMind AI Itinerary](screenshots/tripmind-itinerary.png)

### Recommendations
![TripMind AI Recommendations](screenshots/tripmind-recommendations.png)
## ✨ Overview

TripMind AI simplifies travel planning by coordinating multiple AI agents through LangGraph. Users provide their journey details, and the system generates a structured travel plan based on their destination, dates, budget, travel preferences, and special requirements.

## 🚀 Key Features

- **Destination Research:** Retrieves destination information using external sources.
- **AI Budget Estimation:** Estimates travel expenses across six categories.
- **Personalized Itinerary:** Generates day-by-day travel plans.
- **Travel Recommendations:** Suggests activities and experiences based on user preferences.
- **Budget-Aware Planning:** Considers the available budget when generating recommendations.
- **Input Validation:** Validates travel details, dates, and budget information.
- **Research Status:** Displays the availability of external research sources.
- **Interactive Web Interface:** Provides a Streamlit-based travel planning experience.

## 🧠 Multi-Agent Architecture

TripMind AI uses LangGraph to coordinate specialized agents.

1. Travel Budget Agent
2. Destination Research Agent
3. Itinerary Planning Agent
4. Recommendation Agent
5. Travel Validation Agent

The orchestrator coordinates the workflow and compiles the final travel plan.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| AI / LLM | Google Gemini |
| Agent Framework | LangChain |
| Workflow Orchestration | LangGraph |
| Web Interface | Streamlit |
| Data Validation | Pydantic |
| External Research | Open-Meteo, Wikipedia |
| Environment Management | Python-dotenv |

## 📁 Project Structure

```text
TripMind-AI/
│
├── agents/
│   ├── travel_research_agent.py
│   ├── itinerary_agent.py
│   ├── budget_agent.py
│   ├── recommendation_agent.py
│   ├── travel_validation_agent.py
│   └── orchestrator.py
│
├── tools/
│   └── travel_research_tools.py
│
├── services/
│   └── llm_service.py
│
├── utils/
│   ├── travel_input.py
│   └── travel_context.py
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/simhamnavyasree/TripMind-AI.git
cd TripMind-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
```

Get an API key through Google AI Studio.

Never commit your `.env` file or expose API keys publicly.

### 5. Run the application

```bash
streamlit run app.py
```

## 🧪 Testing

The project includes individual test scripts for its major components:

- Travel input validation
- Budget estimation
- Destination research
- Itinerary generation
- Recommendations
- Multi-agent orchestration

Example:

```bash
python test_orchestrator.py
```

## ⚠️ Current Limitations

- Budget values are AI-generated estimates, not verified live prices.
- Flight and hotel bookings are not supported.
- Weather forecasts depend on the availability of the external forecast service.
- External research availability depends on the respective data sources.

Users should independently verify travel costs, entry requirements, weather, and booking information before travelling.

## 🔮 Future Enhancements – TripMind AI 2.0

- React + TypeScript frontend
- FastAPI backend
- PostgreSQL database
- Pinecone-powered Retrieval-Augmented Generation (RAG)
- Improved multi-agent orchestration
- Persistent trip history and user preferences
- Interactive maps and enhanced travel intelligence
- Expanded automated testing and evaluation

## 👩‍💻 Developer

**Simham Navya Sree**

GitHub: https://github.com/simhamnavyasree

---

**TripMind AI – Plan Smarter. Travel Better.** ✈️