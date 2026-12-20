
from fake_news_detector.ai_fact_checker import analyze_claim


claim = (
    "The World Health Organization has declared a new global "
    "health emergency."
)

# No evidence is supplied yet.
evidence = []

try:
    result = analyze_claim(claim, evidence)

    print("\nAI FACT-CHECKING TEST")
    print("--------------------")
    print(result)

except Exception as error:
    print("\nTEST FAILED")
    print(error)
