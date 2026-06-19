import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/forms.body",
    "https://www.googleapis.com/auth/drive.file",
]


def authenticate():
    creds = None

    # Get absolute paths relative to this auth.py file location
    current_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(current_dir)

    # Place your credentials.json inside your config/ folder at the root level
    config_dir = os.path.join(root_dir, "config")
    os.makedirs(config_dir, exist_ok=True)

    token_path = os.path.join(config_dir, "token.json")
    credentials_path = os.path.join(config_dir, "credentials.json")

    # 1. Look for a previously saved login session token
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    # 2. If there is no valid session, log the user in via the browser window
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing your Google login session token...")
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"Missing OAuth Client File! Please download your credentials desktop JSON "
                    f"from Google Cloud Console and save it exactly here: {credentials_path}"
                )

            print("Opening browser for Google Authentication...")
            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_path, SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Save the authenticated token so you don't have to re-login every time
        with open(token_path, "w") as token:
            token.write(creds.to_json())

    return creds