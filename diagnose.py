#!/usr/bin/env python3
"""
Diagnostic script to check Google Sheets API setup
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from common.config import AGENT_CREDENTIALS, C2_CREDENTIALS, MASTER_SHEET_ID, SCOPES

print("=" * 60)
print("AptSheet - Setup Diagnostic")
print("=" * 60)
print()

# Check credentials files
print("[1] Checking credential files...")
print()

for name, path in [("Agent", AGENT_CREDENTIALS), ("C2", C2_CREDENTIALS)]:
    if os.path.exists(path):
        print(f"  ✅ {name} credentials found: {path}")

        # Check if it's valid JSON
        try:
            import json
            with open(path, 'r') as f:
                data = json.load(f)

            # Check required fields
            required = ['type', 'project_id', 'private_key', 'client_email']
            missing = [field for field in required if field not in data]

            if missing:
                print(f"     ⚠️  Missing fields: {', '.join(missing)}")
            else:
                print(f"     ✅ Valid service account JSON")
                print(f"     📧 Email: {data.get('client_email')}")
        except Exception as e:
            print(f"     ❌ Invalid JSON: {e}")
    else:
        print(f"  ❌ {name} credentials NOT found: {path}")
        print(f"     Create this file with your service account JSON")

print()
print("[2] Checking Master Sheet ID...")
print(f"  📊 Sheet ID: {MASTER_SHEET_ID}")
print()

# Test connection
print("[3] Testing Google Sheets API connection...")
print()

try:
    from google.oauth2 import service_account
    import gspread

    # Test Agent credentials
    print("  Testing Agent credentials...")
    try:
        creds = service_account.Credentials.from_service_account_file(
            AGENT_CREDENTIALS,
            scopes=SCOPES
        )
        client = gspread.authorize(creds)

        # Try to open the master sheet
        sheet = client.open_by_key(MASTER_SHEET_ID)

        print(f"    ✅ Connection successful!")
        print(f"    📊 Sheet title: {sheet.title}")
        print(f"    📧 Service account: {creds.service_account_email}")

        # Check permissions
        try:
            worksheet = sheet.sheet1
            worksheet.get_all_records()
            print(f"    ✅ Read permission: OK")
        except Exception as e:
            print(f"    ❌ Read permission: FAILED")
            print(f"       Error: {e}")

        try:
            # Try to append a test row
            last_row = len(worksheet.get_all_values())
            worksheet.append_row(['TEST', 'TEST', 'TEST', 'TEST', 'TEST', 'TEST', 'TEST'])
            # Remove test row
            worksheet.delete_rows(last_row + 1)
            print(f"    ✅ Write permission: OK")
        except Exception as e:
            print(f"    ❌ Write permission: FAILED")
            print(f"       Error: {e}")

    except FileNotFoundError:
        print(f"    ❌ Credentials file not found: {AGENT_CREDENTIALS}")
    except Exception as e:
        print(f"    ❌ Connection failed: {e}")

        # Check for common errors
        error_str = str(e)
        if "403" in error_str and "insufficient authentication scopes" in error_str:
            print()
            print("    🔴 SCOPE ERROR DETECTED!")
            print()
            print("    This means the service account doesn't have the right permissions.")
            print()
            print("    FIX:")
            print("    1. Go to: https://console.cloud.google.com/iam-admin/serviceaccounts")
            print("    2. Find your service account")
            print("    3. Re-download the JSON key")
            print("    4. Make sure Google Sheets API is enabled:")
            print("       https://console.cloud.google.com/apis/library/sheets.googleapis.com")
            print()
            print("    OR")
            print()
            print("    The service account email needs Editor access to the sheet:")
            print("    1. Open: https://docs.google.com/spreadsheets/d/{MASTER_SHEET_ID}/edit")
            print(f"       https://docs.google.com/spreadsheets/d/{MASTER_SHEET_ID}/edit")
            print("    2. Click 'Share' button (top right)")
            print("    3. Add the service account email with 'Editor' permission")
            print(f"    4. Service account email is in your JSON file: client_email field")

        elif "404" in error_str:
            print()
            print("    🔴 SHEET NOT FOUND!")
            print()
            print("    The master sheet ID may be incorrect, or the service account")
            print("    doesn't have access to it.")
            print()
            print("    FIX:")
            print("    1. Verify sheet exists: https://docs.google.com/spreadsheets/d/{MASTER_SHEET_ID}")
            print("    2. Share the sheet with the service account email (Editor permission)")

    print()

    # Test C2 credentials
    print("  Testing C2 credentials...")
    try:
        creds = service_account.Credentials.from_service_account_file(
            C2_CREDENTIALS,
            scopes=SCOPES
        )
        client = gspread.authorize(creds)
        sheet = client.open_by_key(MASTER_SHEET_ID)

        print(f"    ✅ Connection successful!")
        print(f"    📧 Service account: {creds.service_account_email}")

    except FileNotFoundError:
        print(f"    ❌ Credentials file not found: {C2_CREDENTIALS}")
    except Exception as e:
        print(f"    ❌ Connection failed: {e}")

except ImportError as e:
    print(f"  ❌ Missing dependencies: {e}")
    print(f"     Run: pip install -r requirements.txt")

print()
print("=" * 60)
print("[4] Configuration Summary")
print("=" * 60)
print()
print(f"Master Sheet ID: {MASTER_SHEET_ID}")
print(f"Agent Credentials: {AGENT_CREDENTIALS}")
print(f"C2 Credentials: {C2_CREDENTIALS}")
print(f"API Scopes: {SCOPES}")
print()

print("=" * 60)
print("Diagnostic Complete")
print("=" * 60)
print()
print("If you see errors above, follow the suggested fixes.")
print()
print("Most common issues:")
print("  1. Service account email not added to sheet (Share button)")
print("  2. Google Sheets API not enabled in GCP project")
print("  3. Wrong service account JSON file")
print("  4. Wrong master sheet ID")
print()
