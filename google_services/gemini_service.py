from google import genai
from pathlib import Path

from config.settings import GEMINI_API_KEY
from config.settings import GEMINI_MODEL_NAME


class GeminiService:

    def __init__(self):

        print(
            "[GEMINI] Initializing Gemini Service..."
        )

        self.client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        print(
            "[GEMINI] Gemini Service initialized successfully."
        )

    def test_connection(self):

        print(
            "[GEMINI] Testing Gemini connection..."
        )

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents="What is 2+2"
        )

        print(
            "[GEMINI] Response received."
        )

        return response.text
    
    def extract_bill_data(self, pdf_file_path, prompt_text):
        print()
        print("[GEMINI] Starting bill extraction...")

        print(f"[GEMINI] PDF Path: {pdf_file_path}")

        uploaded_file = self.client.files.upload(
            file=Path(pdf_file_path)
        )

        print("[GEMINI] PDF uploaded successfully.")

        response = self.client.models.generate_content(
            model=GEMINI_MODEL_NAME,
            contents=[
                uploaded_file,
                prompt_text
            ]
        )

        print("[GEMINI] Response received.")

        return response.text