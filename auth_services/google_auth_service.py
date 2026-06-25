from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
import os



SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

TOKEN_PATH = "credentials/token.json"
CLIENT_SECRET_PATH = "credentials/google_user_client_secret.json"


print("[AUTH] Authentication service loaded.")

print(f"[AUTH] Client Secret Exists: {os.path.exists(CLIENT_SECRET_PATH)}")
print(f"[AUTH] Existing Token Exists: {os.path.exists(TOKEN_PATH)}")

def get_credentials():

    print("[AUTH] Starting Google authentication process...")

    creds = None
    print(f"[AUTH] Token file exists: {os.path.exists(TOKEN_PATH)}")

    if os.path.exists(TOKEN_PATH):
        print("[AUTH] Existing token found.")
        print(f"[AUTH] Loading token from: {TOKEN_PATH}")

        creds = Credentials.from_authorized_user_file(
            TOKEN_PATH,
            SCOPES
        )

        if creds and creds.expired and creds.refresh_token:

            try:

                print("[AUTH] Attempting automatic token refresh...")
                creds.refresh(Request())
                print("[AUTH] Token refreshed successfully.")

            except RefreshError:

                print("[AUTH] Refresh token invalid.")
                print("[AUTH] Deleting token.json...")
                if os.path.exists(TOKEN_PATH):
                    os.remove(TOKEN_PATH)
                creds = None

            if not creds:

                flow = InstalledAppFlow.from_client_secrets_file(
                    CLIENT_SECRET_PATH,
                    SCOPES
                )

                creds = flow.run_local_server(
                    port=0
                )

    else:
        print("[AUTH] No existing token found.")
        print("[AUTH] User authentication required.")

    if not creds or not creds.valid:
        print("[AUTH] Launching OAuth browser flow...")

        flow = InstalledAppFlow.from_client_secrets_file(
            CLIENT_SECRET_PATH,
            SCOPES
        )

        creds = flow.run_local_server(port=0)

        print("[AUTH] OAuth authentication completed.")

        print(f"[AUTH] Saving token to: {TOKEN_PATH}")

        with open(TOKEN_PATH, "w") as token:
            token.write(creds.to_json())

        print("[AUTH] Token saved successfully.")

    else:

        print("[AUTH] Existing token is valid.")
        print("[AUTH] Browser authentication not required.")

    print("[AUTH] Google authentication completed successfully.")

    return creds