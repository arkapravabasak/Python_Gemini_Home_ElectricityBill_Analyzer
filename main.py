from auth_services.google_auth_service import get_credentials
from google_services.sheets_service import GoogleSheetsService
from google_services.gmail_service import GmailService
from google_services.gemini_service import GeminiService
from google_services.drive_service import GoogleDriveService


from config.settings import (
    SPREADSHEET_NAME,
    BILLS_WORKSHEET,
    BILL_SUBJECT_KEYWORDS,
    PDF_DOWNLOAD_FOLDER,
    PROMPT_FILE_PATH
)

import requests
import json
import os

print()
print("===================================")
print("HTTP TEST")
print("===================================")

response = requests.get(
    "https://gmail.googleapis.com"
)

print(f"Status Code: {response.status_code}")

print()
print("===================================")
print("GMAIL TEST")
print("===================================")

gmail_service = GmailService()
messages = gmail_service.get_latest_emails(10)
print(f"No. of mails retrieved: {len(messages)}")

print()
print("========================")
print("GEMINI CONNECTION TEST")
print("========================")

gemini_service = GeminiService()

#response = gemini_service.test_connection()

#print(response)

def load_prompt(prompt_file_path):
    print(f"[MAIN] Read Prompt Text from File")
    with open(prompt_file_path, "r", encoding="utf-8") as file:        
        return file.read()


print("===================================")
print("Home Electricity Bill Analyzer")
print("Python + Gemini Edition")
print("===================================")

print("[MAIN] Starting application...")

creds = get_credentials()

print("[MAIN] Credentials object received.")

print(f"[MAIN] Credentials Valid: {creds.valid}")

print("[MAIN] Authentication test completed.")
print("[MAIN] Application execution finished.")

print("[MAIN] Initializing Sheets Service...")

sheets_service = GoogleSheetsService()

df = sheets_service.load_sheet_as_dataframe(
    SPREADSHEET_NAME,
    BILLS_WORKSHEET
)

print(df.head(3))

print()
print("===================================")
print("BILL EMAIL SEARCH")
print("===================================")

prompt_text = load_prompt(PROMPT_FILE_PATH)
print(f"[MAIN] Prompt text loaded. Running Gmail Service to fetch emails")
gmail_service = GmailService()
drive_service = GoogleDriveService()

bill_emails = gmail_service.get_bill_emails()

for index, email in enumerate(bill_emails, start=1):

    print()
    print(f"Processing start for Bill Email #{index}")
    print(email)
    print(f"Save to path {PDF_DOWNLOAD_FOLDER}.")
    pdf_file_path = gmail_service.download_pdf_attachment(email["id"], PDF_DOWNLOAD_FOLDER)
    if not pdf_file_path:
        print("[MAIN] PDF download failed. Skipping email.")
        continue
    else:
        print(f"[MAIN] Running AI Agent on Downloaded File.")        
        json_response = gemini_service.extract_bill_data(pdf_file_path,prompt_text)            
        print()
        print("RAW GEMINI RESPONSE:")
        print("===================")
        print(json_response)
        print("===================")
        
        captured_bill_data = json.loads(json_response)
        print()        
        print("Parsed JSON:")
        print("===================")
        print(captured_bill_data)
        print(f"[MAIN] Consumer Number: {captured_bill_data['consumer_number']}")
        print(f"[MAIN] Bill Amount: {captured_bill_data['bill_amount']}")
        print("===================")
        print("[MAIN] Uploading Bill PDF File...")
        #drive_service = GoogleDriveService()

        drive_file_id = drive_service.upload_file(pdf_file_path)

        if drive_file_id is None:
            print("[MAIN] Drive upload failed.")
            captured_bill_data["processing_status"] = "Failed"
            continue
        
        captured_bill_data["drive_file_id"] = drive_file_id
        captured_bill_data["pdf_filename"] = os.path.basename(pdf_file_path)
        captured_bill_data["processing_status"] = "Processed"        
        print(f"[MAIN] Uploaded File ID: {captured_bill_data['drive_file_id']}")
        print(f"[MAIN] Append Captured Data to Google Sheet...")
        sheet_updated = sheets_service.append_bill_record(
            captured_bill_data
        )

        if not sheet_updated:
            print("[MAIN] Google Sheet update failed.")
            continue

        print()
        print("===================================")
        print("DELETE LOCAL PDF")
        print("===================================")

        try:

            os.remove(pdf_file_path)

            print(f"[FILE] Deleted : {pdf_file_path}")

        except Exception as ex:

            print(f"[FILE] Failed to delete PDF.")

            print(str(ex))

            continue

        email_marked = gmail_service.mark_email_as_read(
            email["id"]
        )

        if not email_marked:

            print("[MAIN] Failed to mark email as read.")

            continue



    print(f"[MAIN] Processing end for Bill Email #{index}")