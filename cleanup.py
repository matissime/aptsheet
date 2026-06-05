#!/usr/bin/env python3
"""
Cleanup Script - AptSheet C2 Framework
Removes all Google Sheets, agent state, and runtime data
Preserves credentials and OAuth tokens

CAUTION: This will DELETE all sheets and data!
"""
import sys
import os
from pathlib import Path

# Add project root to path
_project_root = str(Path(__file__).parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

# Check dependencies before importing
def check_dependencies():
    """Check if required dependencies are installed"""
    missing = []
    try:
        import gspread
    except ImportError:
        missing.append('gspread')

    try:
        import google.auth
    except ImportError:
        missing.append('google-auth')

    try:
        import googleapiclient
    except ImportError:
        missing.append('google-api-python-client')

    if missing:
        print("\n[!] ERROR: Missing required Python packages")
        print(f"[!] Missing: {', '.join(missing)}")
        print("\n[*] Install dependencies with:")
        print("    pip install -r requirements.txt")
        print("\n    Or install individually:")
        print(f"    pip install {' '.join(missing)}")
        print()
        return False
    return True

if not check_dependencies():
    sys.exit(1)

from common.config import MASTER_SHEET_ID, C2_CREDENTIALS
from common.sheet_manager import SheetManager
import json
import time


def confirm_cleanup():
    """Ask user to confirm cleanup operation"""
    print("╔══════════════════════════════════════════════════════════════════════╗")
    print("║               CLEANUP - AptSheet C2 Framework                        ║")
    print("╚══════════════════════════════════════════════════════════════════════╝")
    print()
    print("⚠️  WARNING: This will DELETE:")
    print("   • All Google Sheets (master sheet + agent sheets)")
    print("   • Agent state files (.agent_state.json)")
    print("   • Master config (keys/master_config.json)")
    print("   • Reconstructed files (reconstructed/)")
    print("   • Server logs (server.log)")
    print("   • PID files (.server.pid)")
    print()
    print("✅ This will PRESERVE:")
    print("   • Credentials (keys/*.json - service accounts)")
    print("   • OAuth token (keys/user_token.pickle)")
    print()

    response = input("Are you sure you want to proceed? (type 'yes' to confirm): ")
    return response.lower() == 'yes'


def delete_google_sheets():
    """Delete all Google Sheets created by the framework"""
    print("\n[*] Deleting Google Sheets...")

    try:
        # Initialize sheet manager with C2 credentials (has OAuth)
        manager = SheetManager(C2_CREDENTIALS)

        sheets_deleted = 0

        # Get list of all sheets
        try:
            all_files = manager.client.list_spreadsheet_files()

            # Filter for AptSheet-related sheets
            aptsheet_sheets = [
                f for f in all_files
                if 'AptSheet' in f.get('name', '')
                or 'Agent_' in f.get('name', '')
                or f['id'] == MASTER_SHEET_ID
            ]

            print(f"[*] Found {len(aptsheet_sheets)} AptSheet-related sheets")

            for sheet_file in aptsheet_sheets:
                sheet_id = sheet_file['id']
                sheet_name = sheet_file.get('name', 'Unknown')

                try:
                    print(f"[*] Deleting: {sheet_name} ({sheet_id[:8]}...)")
                    manager.client.del_spreadsheet(sheet_id)
                    sheets_deleted += 1
                    time.sleep(0.5)  # Rate limiting
                except Exception as e:
                    print(f"[!] Failed to delete {sheet_name}: {e}")

            print(f"[+] Deleted {sheets_deleted} Google Sheets")

        except AttributeError:
            # Fallback: Try to delete master sheet only
            print("[*] Using fallback method (delete master sheet only)...")
            if MASTER_SHEET_ID:
                try:
                    manager.client.del_spreadsheet(MASTER_SHEET_ID)
                    print(f"[+] Deleted master sheet: {MASTER_SHEET_ID}")
                    sheets_deleted = 1
                except Exception as e:
                    print(f"[!] Failed to delete master sheet: {e}")
            else:
                print("[!] No master sheet ID found in config")

        return sheets_deleted

    except Exception as e:
        print(f"[!] Error during sheet deletion: {e}")
        import traceback
        traceback.print_exc()
        return 0


def delete_local_files():
    """Delete local state and runtime files"""
    print("\n[*] Cleaning up local files...")

    project_root = Path(__file__).parent
    files_deleted = 0

    # Files to delete
    files_to_delete = [
        # Agent state
        project_root / '.agent_state.json',
        project_root / 'agent' / '.agent_state.json',

        # Master config
        project_root / 'keys' / 'master_config.json',

        # Server files
        project_root / 'server.log',
        project_root / '.server.pid',

        # Database
        project_root / 'c2_state.db',

        # Any leftover state files
        project_root / '.state.json',
    ]

    # Directories to clean
    dirs_to_clean = [
        # Reconstructed files
        project_root / 'reconstructed',
    ]

    # Delete individual files
    for file_path in files_to_delete:
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"[+] Deleted: {file_path.name}")
                files_deleted += 1
            except Exception as e:
                print(f"[!] Failed to delete {file_path.name}: {e}")

    # Clean directories
    for dir_path in dirs_to_clean:
        if dir_path.exists():
            try:
                import shutil
                shutil.rmtree(dir_path)
                print(f"[+] Cleaned directory: {dir_path.name}/")
                files_deleted += 1
            except Exception as e:
                print(f"[!] Failed to clean {dir_path.name}/: {e}")

    print(f"[+] Cleaned up {files_deleted} local files/directories")
    return files_deleted


def preserve_check():
    """Verify that credentials are preserved"""
    print("\n[*] Verifying preserved files...")

    project_root = Path(__file__).parent
    preserved_files = [
        project_root / 'keys' / 'c2_service_account.json',
        project_root / 'keys' / 'agent_service_account.json',
        project_root / 'keys' / 'user_token.pickle',
        project_root / 'keys' / 'client_secret.json',
    ]

    preserved_count = 0
    for file_path in preserved_files:
        if file_path.exists():
            print(f"[✓] Preserved: {file_path.name}")
            preserved_count += 1

    if preserved_count > 0:
        print(f"[+] {preserved_count} credential files preserved")
    else:
        print("[!] Warning: No credential files found (this is okay if not set up yet)")


def main():
    """Main cleanup function"""
    print()

    # Confirm with user
    if not confirm_cleanup():
        print("\n[*] Cleanup cancelled by user")
        return 0

    print("\n" + "=" * 70)
    print("Starting cleanup...")
    print("=" * 70)

    # Delete Google Sheets
    sheets_deleted = delete_google_sheets()

    # Delete local files
    files_deleted = delete_local_files()

    # Verify preserved files
    preserve_check()

    # Summary
    print("\n" + "=" * 70)
    print("CLEANUP COMPLETE")
    print("=" * 70)
    print(f"  Google Sheets deleted:   {sheets_deleted}")
    print(f"  Local files cleaned:     {files_deleted}")
    print()
    print("✅ System is now clean!")
    print()
    print("To start fresh:")
    print("  1. ./run.sh server    # Start C2 (will auto-create new master sheet)")
    print("  2. ./run.sh agent     # Deploy agent (will auto-register)")
    print()

    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n[*] Cleanup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[!] Cleanup failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
