import os

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from auth_services.google_auth_service import get_credentials

from config.settings import (
    DRIVE_FOLDER_ID,
    DRIVE_FOLDER_NAME
)


class GoogleDriveService:

    def __init__(self):

        print("[DRIVE] Initializing Google Drive Service...")

        self.creds = get_credentials()

        self.service = build(
            "drive",
            "v3",
            credentials=self.creds
        )

        print("[DRIVE] Google Drive Service initialized successfully.")

    ###########################################################################
    # Upload PDF File
    ###########################################################################

    def upload_file(
        self,
        file_path
    ):

        print()
        print("===================================================")
        print("GOOGLE DRIVE UPLOAD")
        print("===================================================")

        try:

            file_name = os.path.basename(file_path)

            print(f"[DRIVE] File Name      : {file_name}")
            print(f"[DRIVE] Local Path     : {file_path}")
            print(f"[DRIVE] Target Folder  : {DRIVE_FOLDER_NAME}")

            ###################################################################
            # Check whether the same file already exists
            ###################################################################

            print("[DRIVE] Checking existing files...")

            query = (
                f"name='{file_name}' "
                f"and '{DRIVE_FOLDER_ID}' in parents "
                f"and trashed=false"
            )

            results = (
                self.service.files()
                .list(
                    q=query,
                    fields="files(id,name)"
                )
                .execute()
            )

            existing_files = results.get("files", [])

            if len(existing_files) > 0:

                print(
                    f"[DRIVE] Existing file found ({len(existing_files)})."
                )

                for existing_file in existing_files:

                    print(
                        f"[DRIVE] Deleting existing file : {existing_file['name']}"
                    )

                    (
                        self.service.files()
                        .delete(
                            fileId=existing_file["id"]
                        )
                        .execute()
                    )

                print("[DRIVE] Existing file(s) deleted.")

            else:

                print("[DRIVE] No existing file found.")

            ###################################################################
            # Upload File
            ###################################################################

            print("[DRIVE] Uploading PDF...")

            metadata = {
                "name": file_name,
                "parents": [DRIVE_FOLDER_ID]
            }

            media = MediaFileUpload(
                file_path,
                mimetype="application/pdf",
                resumable=True
            )

            uploaded_file = (
                self.service.files()
                .create(
                    body=metadata,
                    media_body=media,
                    fields="id,name"
                )
                .execute()
            )

            drive_file_id = uploaded_file["id"]

            print("[DRIVE] Upload completed successfully.")
            print(f"[DRIVE] File Name : {uploaded_file['name']}")
            print(f"[DRIVE] File ID   : {drive_file_id}")

            print("===================================================")

            return drive_file_id

        except Exception as ex:

            print()

            print("===================================================")
            print("[DRIVE] ERROR")
            print("===================================================")

            print(str(ex))

            return None