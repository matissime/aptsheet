#!/usr/bin/env python3
"""
Setup OAuth 2.0 user credentials for personal Gmail accounts
This allows creating sheets in YOUR Drive without domain-wide delegation
"""
import sys
import os
from pathlib import Path

_project_root = str(Path(__file__).parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


def create_oauth_credentials():
    """
    Interactive OAuth 2.0 flow to get user credentials
    """
    print("=" * 70)
    print("OAuth 2.0 Setup - User Credentials")
    print("=" * 70)
    print()

    print("This will:")
    print("  1. Open your browser for Google authentication")
    print("  2. Ask you to grant permissions to the app")
    print("  3. Save credentials for automatic use")
    print()

    # Check if client_secret exists
    client_secret_path = Path('keys/client_secret.json')

    if not client_secret_path.exists():
        print("❌ OAuth client credentials not found!")
        print()
        print("You need to create an OAuth 2.0 Client ID first:")
        print()
        print("Step 1: Go to Google Cloud Console")
        print("  https://console.cloud.google.com/apis/credentials?project=YOUR_PROJECT_ID")
        print()
        print("Step 2: Click '+ CREATE CREDENTIALS' → 'OAuth client ID'")
        print()
        print("Step 3: Application type: 'Desktop app'")
        print("  Name: AptSheet C2")
        print()
        print("Step 4: Click 'CREATE'")
        print()
        print("Step 5: Download the JSON file")
        print()
        print("Step 6: Save it as:")
        print(f"  {client_secret_path.absolute()}")
        print()
        print("Then run this script again:")
        print("  python3 setup_oauth.py")
        print()
        return False

    print(f"✅ Found OAuth client: {client_secret_path}")
    print()

    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        import pickle

        SCOPES = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]

        credentials = None
        token_path = Path('keys/user_token.pickle')

        # Load existing token if available
        if token_path.exists():
            print("[*] Found existing token, loading...")
            with open(token_path, 'rb') as token:
                credentials = pickle.load(token)

        # Refresh or create new credentials
        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                print("[*] Token expired, refreshing...")
                credentials.refresh(Request())
            else:
                print("[*] Starting OAuth flow...")
                print()

                flow = InstalledAppFlow.from_client_secrets_file(
                    str(client_secret_path),
                    SCOPES
                )

                # Always use manual mode (works on SSH and local)
                flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
                auth_url, _ = flow.authorization_url(prompt='consent')

                print("=" * 70)
                print("📋 OAUTH AUTHENTICATION REQUIRED")
                print("=" * 70)
                print()
                print("1. Open this URL in your browser (copy/paste or click):")
                print()
                print(f"   \033]8;;{auth_url}\033\\{auth_url}\033]8;;\033\\")
                print()
                print("2. Login with your Google account")
                print("3. Click 'Allow' to grant permissions")
                print("4. Copy the authorization code shown")
                print("5. Paste it below and press Enter")
                print()
                print("-" * 70)

                auth_code = input("Enter authorization code: ").strip()

                if not auth_code:
                    raise ValueError("Authorization code cannot be empty")

                print()
                print("[*] Exchanging code for credentials...")

                flow.fetch_token(code=auth_code)
                credentials = flow.credentials

            # Save the credentials for next time
            print("[*] Saving credentials...")
            with open(token_path, 'wb') as token:
                pickle.dump(credentials, token)

            print(f"[+] Credentials saved to: {token_path}")

        # Test the credentials
        print()
        print("[*] Testing credentials by creating a test sheet...")

        from googleapiclient.discovery import build

        drive = build('drive', 'v3', credentials=credentials)

        file = drive.files().create(
            body={
                'name': 'AptSheet_OAuth_Test',
                'mimeType': 'application/vnd.google-apps.spreadsheet'
            },
            fields='id'
        ).execute()

        sheet_id = file['id']

        print()
        print("✅ SUCCESS!")
        print("=" * 70)
        print(f"Test sheet created: {sheet_id}")
        print(f"URL: https://docs.google.com/spreadsheets/d/{sheet_id}/edit")
        print()
        print("Check your Google Drive - you should see the test sheet!")
        print()

        # Cleanup
        print("[*] Cleaning up test sheet...")
        drive.files().delete(fileId=sheet_id).execute()
        print("[+] Test sheet deleted")

        print()
        print("=" * 70)
        print("✅ OAUTH SETUP COMPLETE")
        print("=" * 70)
        print()
        print("Your credentials are saved at:")
        print(f"  {token_path.absolute()}")
        print()
        print("The C2 framework will now use YOUR credentials to create sheets")
        print("in YOUR Drive (15 GB available).")
        print()
        print("Next step:")
        print("  ./run.sh start-server")
        print()

        return True

    except ImportError as e:
        print(f"❌ Missing required library: {e}")
        print()
        print("Install OAuth libraries:")
        print("  pip install google-auth-oauthlib")
        print()
        return False

    except Exception as e:
        print()
        print("❌ ERROR")
        print("=" * 70)
        print(f"{e}")
        print()

        import traceback
        traceback.print_exc()

        return False


def main():
    print()
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║     OAuth 2.0 Setup (No Domain Delegation Needed!)              ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()

    success = create_oauth_credentials()

    if success:
        return 0
    else:
        return 1


if __name__ == '__main__':
    sys.exit(main())
