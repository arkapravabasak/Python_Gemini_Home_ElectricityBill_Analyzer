from dotenv import load_dotenv
import os

load_dotenv()

# =====================================
# GEMINI CONFIGURATION
# =====================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PROMPT_FILE_PATH = ("config/prompt/gemini_bill_data_extractor_prompt.txt")
GEMINI_MODEL_NAME = "gemini-2.5-flash"

# =====================================
# GOOGLE AUTH CONFIGURATION
# =====================================

TOKEN_PATH = "credentials/token.json"
CLIENT_SECRET_PATH = "credentials/google_user_client_secret.json"

# =====================================
# GOOGLE SHEETS CONFIGURATION
# =====================================

SPREADSHEET_NAME = "Home Electricity Bill Analyzer - Python"
BILLS_WORKSHEET = "BillData"

# =====================================
# LOCAL FOLDERS
# =====================================

DATA_FOLDER = "data"
LOG_FOLDER = "logs"
PDF_DOWNLOAD_FOLDER = r"D:\CodingPractice\AI_Home_ElectricityBill_Analyzer"


# =====================================
# EMAIL FILTER CONFIGURATION
# =====================================

BILL_SENDER_EMAILS = [
    "arkaprava.basak@outlook.com",
    "indiramitra20@yahoo.com"
]

BILL_SUBJECT_KEYWORDS = [
    "LT E-BILL",
    "Electricity Bill",
    "Energy Bill",
    "Current Bill",
    "Monthly Bill"
]

# =====================================
# CESC EMAIL CONFIGURATION
# =====================================

CESC_SUBJECT = "LT E-BILL"

MAX_EMAILS_TO_SCAN = 50

print("[SETTINGS] Settings loaded")
print(f"[SETTINGS] CESC_SUBJECT = {CESC_SUBJECT}")