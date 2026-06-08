import gspread
import pandas as pd

from google.auth.transport.requests import Request

from auth_services.google_auth_service import get_credentials


class GoogleSheetsService:

    def __init__(self):

        print("[SHEETS] Initializing Google Sheets Service...")

        self.creds = get_credentials()

        self.client = gspread.authorize(self.creds)

        print("[SHEETS] Google Sheets Service initialized successfully.")

    def load_sheet_as_dataframe(self, spreadsheet_name, worksheet_name):

        print(f"[SHEETS] Opening spreadsheet: {spreadsheet_name}")

        spreadsheet = self.client.open(spreadsheet_name)

        worksheet = spreadsheet.worksheet(worksheet_name)

        print(f"[SHEETS] Reading worksheet: {worksheet_name}")

        records = worksheet.get_all_records()

        df = pd.DataFrame(records)

        print(f"[SHEETS] Rows Loaded: {len(df)}")

        return df