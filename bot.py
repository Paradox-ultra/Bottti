import os
import time
import pytz
from datetime import datetime
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle

# Constants
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
CHECK_INTERVAL = 60  # in seconds

def get_authenticated_service():
    """Authenticate with YouTube API and return service object."""
    creds = None

    # Detect if running on Render
    on_render = os.environ.get("RENDER", False)

    if on_render:
        # Paths for secret files on Render
        client_secret_path = "/etc/secrets/client_secret.json"
        token_path = "/etc/secrets/token.json"
    else:
        # Local paths
        client_secret_path = "client_secret.json"
        token_path = "token.json"

    # Load existing token if available
    if os.path.exists(token_path):
        with open(token_path, "rb") as token:
            creds = pickle.load(token)

    # If no valid credentials, authenticate locally
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # On Render: Can't open browser, so must have token.json ready
            if on_render:
                raise Exception("No valid credentials found on Render. Upload token.json as a secret file.")
            else:
                # Local authentication
                flow = InstalledAppFlow.from_client_secrets_file(client_secret_path, SCOPES)
                creds = flow.run_local_server(port=0)

        # Save token
        with open(token_path, "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)


def main_loop():
    yt = get_authenticated_service()
    print("YouTube bot started...")
    while True:
        now = datetime.now(pytz.utc)
        print(f"Checking at {now}")
        # Your bot logic here...
        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main_loop()
