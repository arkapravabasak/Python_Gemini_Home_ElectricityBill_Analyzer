import gspread
import pandas as pd

from google.auth.transport.requests import Request

from auth_services.google_auth_service import get_credentials

from config.settings import (
    SPREADSHEET_NAME,
    BILLS_WORKSHEET
)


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
    
        ###########################################################################
    # Append / Update Bill Record
    ###########################################################################

    def append_bill_record(
        self,
        captured_bill_data
    ):

        print()
        print("===================================================")
        print("GOOGLE SHEETS")
        print("===================================================")

        try:

            print(f"[SHEETS] Opening Spreadsheet : {SPREADSHEET_NAME}")

            spreadsheet = self.client.open(
                SPREADSHEET_NAME
            )

            worksheet = spreadsheet.worksheet(
                BILLS_WORKSHEET
            )

            row = [

                captured_bill_data["pdf_filename"],
                captured_bill_data["bill_number"],
                captured_bill_data["consumer_number"],
                captured_bill_data["apartment"],
                captured_bill_data["bill_year"],
                captured_bill_data["bill_month"],
                captured_bill_data["bill_date"],
                captured_bill_data["due_date"],
                captured_bill_data["units_consumed"],
                captured_bill_data["bill_amount"],
                captured_bill_data["drive_file_id"],
                captured_bill_data["processing_status"]

            ]

            print("[SHEETS] Checking existing records...")

            records = worksheet.get_all_records()

            for row_index, existing_record in enumerate(records, start=2):

                if existing_record["FileName"] != captured_bill_data["pdf_filename"]:
                    continue

                print("[SHEETS] Existing record found.")

                status = str(
                    existing_record.get("Status", "")
                ).strip().lower()

                ###################################################################
                # Already processed
                ###################################################################

                if status == "processed":

                    print("[SHEETS] Record already processed.")
                    print("[SHEETS] Skipping append.")

                    return True

                ###################################################################
                # Failed previously
                ###################################################################

                if status.lower == "failed":

                    print("[SHEETS] Previous record failed.")
                    print("[SHEETS] Updating existing row...")

                    end_column = "L"

                    worksheet.update(
                        f"A{row_index}:{end_column}{row_index}",
                        [row]
                    )

                    print("[SHEETS] Existing row updated successfully.")

                    return True

            #######################################################################
            # No record found
            #######################################################################

            print("[SHEETS] No existing record found.")
            print("[SHEETS] Appending new row...")

            worksheet.append_row(
                row,
                value_input_option="USER_ENTERED"
            )

            print("[SHEETS] Row appended successfully.")

            return True

        except Exception as ex:

            print()
            print("===================================================")
            print("[SHEETS] ERROR")
            print("===================================================")

            print(str(ex))

            return False