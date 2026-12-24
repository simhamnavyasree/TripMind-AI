from services.llm_service import get_gemini_model

model = get_gemini_model()

response = model.invoke(
    "You are TripMind AI. Introduce yourself in two sentences."
)

for item in response.content:
    if item["type"] == "text":
        print(item["text"])