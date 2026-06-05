"""
Master sheet auto-setup
Creates and initializes master registration sheet on first C2 launch
"""
import os
import json
from pathlib import Path
import sys
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from common.config import C2_CREDENTIALS, MASTER_COLUMNS, SCOPES
from common.sheet_manager import SheetManager


class MasterSheetSetup:
    """Handles automatic master sheet creation and configuration"""

    def __init__(self):
        self.config_file = Path(__file__).parent.parent / 'keys' / 'master_config.json'
        self.master_sheet_id = None

    def load_existing_config(self) -> bool:
        """Load existing master sheet configuration"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.master_sheet_id = config.get('master_sheet_id')
                    return bool(self.master_sheet_id)
            except Exception as e:
                print(f"[!] Error loading master config: {e}")
                return False
        return False

    def save_config(self):
        """Save master sheet configuration"""
        try:
            # Ensure keys directory exists
            self.config_file.parent.mkdir(parents=True, exist_ok=True)

            config = {
                'master_sheet_id': self.master_sheet_id,
                'created_at': self._get_timestamp(),
                'title': 'AptSheet Master Registry'
            }

            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)

            print(f"[+] Master configuration saved: {self.config_file}")

        except Exception as e:
            print(f"[!] Error saving config: {e}")

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()

    def create_master_sheet(self) -> str:
        """Create new master sheet and return its ID"""
        try:
            print("[*] Creating master registration sheet...")

            # Connect to Google Sheets API
            sheet_manager = SheetManager(C2_CREDENTIALS)

            # Create new sheet
            sheet_title = "AptSheet_Master_Registry"
            sheet_id = sheet_manager.create_sheet(sheet_title)

            print(f"[+] Master sheet created: {sheet_id}")
            print(f"[+] Title: {sheet_title}")

            # Initialize with headers
            import gspread
            from google.oauth2 import service_account

            creds = service_account.Credentials.from_service_account_file(
                C2_CREDENTIALS,
                scopes=SCOPES
            )
            client = gspread.authorize(creds)
            sheet = client.open_by_key(sheet_id)
            worksheet = sheet.sheet1

            # Set headers
            worksheet.append_row(MASTER_COLUMNS)

            # Format header row (bold)
            worksheet.format('A1:G1', {
                'textFormat': {'bold': True},
                'backgroundColor': {'red': 0.9, 'green': 0.9, 'blue': 0.9}
            })

            print(f"[+] Master sheet initialized with headers")
            print(f"[+] Columns: {', '.join(MASTER_COLUMNS)}")

            return sheet_id

        except Exception as e:
            print(f"[!] Failed to create master sheet: {e}")
            raise

    def verify_master_sheet(self, sheet_id: str) -> bool:
        """Verify master sheet exists and is accessible"""
        try:
            import gspread
            from google.oauth2 import service_account

            creds = service_account.Credentials.from_service_account_file(
                C2_CREDENTIALS,
                scopes=SCOPES
            )
            client = gspread.authorize(creds)
            sheet = client.open_by_key(sheet_id)

            # Try to read headers
            worksheet = sheet.sheet1
            headers = worksheet.row_values(1)

            if headers == MASTER_COLUMNS:
                print(f"[+] Master sheet verified: {sheet.title}")
                return True
            else:
                print(f"[!] Master sheet exists but has wrong headers")
                print(f"    Expected: {MASTER_COLUMNS}")
                print(f"    Found: {headers}")
                return False

        except Exception as e:
            print(f"[!] Master sheet verification failed: {e}")
            return False

    def setup(self) -> str:
        """
        Setup master sheet (create if needed, load if exists)
        Returns: master_sheet_id
        """
        print("=" * 60)
        print("Master Sheet Setup")
        print("=" * 60)
        print()

        # Try to load existing configuration
        if self.load_existing_config():
            print(f"[*] Found existing master sheet configuration")
            print(f"[*] Sheet ID: {self.master_sheet_id}")

            # Verify it's still accessible
            if self.verify_master_sheet(self.master_sheet_id):
                print(f"[+] Using existing master sheet")
                return self.master_sheet_id
            else:
                print(f"[!] Existing master sheet not accessible")
                print(f"[*] Will create a new one")

        # Create new master sheet
        print("[*] No existing master sheet found")
        self.master_sheet_id = self.create_master_sheet()

        # Save configuration
        self.save_config()

        print()
        print("=" * 60)
        print("Master Sheet Ready")
        print("=" * 60)
        print(f"Sheet ID: {self.master_sheet_id}")
        print(f"URL: https://docs.google.com/spreadsheets/d/{self.master_sheet_id}/edit")
        print()
        print("[*] This ID has been saved to: keys/master_config.json")
        print("[*] You can also set it via environment variable:")
        print(f"    export APTSHEET_MASTER_ID='{self.master_sheet_id}'")
        print()

        return self.master_sheet_id


def auto_setup_master() -> str:
    """
    Auto-setup master sheet on first launch
    Returns: master_sheet_id
    """
    setup = MasterSheetSetup()
    return setup.setup()


if __name__ == '__main__':
    # Run setup manually
    master_id = auto_setup_master()
    print(f"\n✅ Master Sheet ID: {master_id}")
