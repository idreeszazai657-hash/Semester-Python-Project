
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: Gemini API key was not found.")
else:
    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Explain fake news detection in two simple sentences."
        )

        print("\nGEMINI CONNECTION SUCCESSFUL!")
        print("--------------------------------")
        print(response.text)

    except Exception as error:
        print("\nGEMINI CONNECTION FAILED!")
        print("Error:", error)
