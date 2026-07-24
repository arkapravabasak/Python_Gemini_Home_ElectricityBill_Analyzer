from googleapiclient.discovery import build

from auth_services.google_auth_service import get_credentials

from config.settings import CESC_SUBJECT

import base64
import os


class GmailService:

    def __init__(self):

        print("[GMAIL] Initializing Gmail Service...")

        self.creds = get_credentials()

        self.service = build(
            "gmail",
            "v1",
            credentials=self.creds
        )

        print("[GMAIL] Gmail Service initialized successfully.")

    def get_latest_emails(self, max_results=10):

        print(
            f"[GMAIL] Retrieving latest {max_results} emails..."
        )

        results = self.service.users().messages().list(
            userId="me",
            maxResults=max_results
        ).execute()

        messages = results.get("messages", [])

        print(
            f"[GMAIL] Emails Retrieved: {len(messages)}"
        )

        return messages

    def get_email_details(self, message_id):

        message = self.service.users().messages().get(
            userId="me",
            id=message_id,
            format="metadata"
        ).execute()

        headers = message["payload"]["headers"]

        subject = ""
        sender = ""
        date = ""

        for header in headers:

            if header["name"] == "Subject":
                subject = header["value"]

            elif header["name"] == "From":
                sender = header["value"]

            elif header["name"] == "Date":
                date = header["value"]

        return {
            "subject": subject,
            "sender": sender,
            "date": date
        }
    
    def get_bill_emails(self):


        print(f"[GMAIL] Searching for bill emails with subject '{CESC_SUBJECT}'...")

        results = self.service.users().messages().list(
            userId="me",
            q=f'is:unread has:attachment subject:"{CESC_SUBJECT}"'
        ).execute()

        messages = results.get("messages", [])

        print(
            f"[GMAIL] Matching Emails Found: {len(messages)}"
        )

        matching_emails = []

        for message in messages:

            email_details = self.get_email_details(
                message["id"]
            )

            matching_emails.append(
                {
                    "id": message["id"],
                    "subject": email_details["subject"],
                    "sender": email_details["sender"],
                    "date": email_details["date"]
                }
            )

        return matching_emails

    def download_pdf_attachment(self, message_id, pdf_destination_local_path):

        print()
        print(f"[GMAIL] Processing Message ID: {message_id}")

        message = self.service.users().messages().get(
            userId="me",
            id=message_id
        ).execute()

        payload = message.get("payload", {})
        parts = payload.get("parts", [])

        if not parts:

            print("[GMAIL] No attachments found.")

            return None

        for part in parts:

            filename = part.get("filename", "")

            if not filename.lower().endswith(".pdf"):
                continue

            print(f"[GMAIL] PDF Found: {filename}")

            attachment_id = (
                part
                .get("body", {})
                .get("attachmentId")
            )

            if not attachment_id:

                print(
                    "[GMAIL] Attachment ID not found."
                )

                continue

            attachment = (
                self.service
                .users()
                .messages()
                .attachments()
                .get(
                    userId="me",
                    messageId=message_id,
                    id=attachment_id
                )
                .execute()
            )

            attachment_data = attachment["data"]

            file_data = base64.urlsafe_b64decode(
                attachment_data
            )

            os.makedirs(
                pdf_destination_local_path,
                exist_ok=True
            )

            file_path = os.path.join(
                pdf_destination_local_path,
                filename
            )

            print(
                f"[GMAIL] Saving PDF: {file_path}"
            )

            with open(
                file_path,
                "wb"
            ) as pdf_file:

                pdf_file.write(file_data)

            print(
                "[GMAIL] PDF downloaded successfully."
            )

            return file_path

        print(
            "[GMAIL] No PDF attachment found."
        )

        #return None
        return file_path
    
    ###########################################################################
    # Mark Email as Read
    ###########################################################################

    def mark_email_as_read(
        self,
        message_id
    ):

        print()
        print("===================================================")
        print("MARK EMAIL AS READ")
        print("===================================================")

        try:

            self.service.users().messages().modify(

                userId="me",

                id=message_id,

                body={

                    "removeLabelIds": [

                        "UNREAD"

                    ]

                }

            ).execute()

            print("[GMAIL] Email marked as read.")

            return True

        except Exception as ex:

            print("[GMAIL] Failed to mark email as read.")

            print(str(ex))

            return False