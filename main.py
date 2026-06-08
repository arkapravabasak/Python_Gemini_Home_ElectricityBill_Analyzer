from auth_services.google_auth_service import get_credentials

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