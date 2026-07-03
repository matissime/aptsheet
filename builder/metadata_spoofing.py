"""
Metadata Spoofing - Make binaries look legitimate
Adds realistic version info and file properties

EDUCATIONAL USE ONLY
"""
import os
import sys
import subprocess
import json
from pathlib import Path
from typing import Dict, Optional

# Setup project imports
from common import import_helper


class MetadataSpoofing:
    """Spoof binary metadata to appear legitimate"""

    # Predefined legitimate-looking metadata templates
    TEMPLATES = {
        'microsoft_update': {
            'CompanyName': 'Microsoft Corporation',
            'FileDescription': 'Windows Update Service',
            'FileVersion': '10.0.19041.1234',
            'InternalName': 'wuauserv.exe',
            'LegalCopyright': '© Microsoft Corporation. All rights reserved.',
            'OriginalFilename': 'wuauserv.exe',
            'ProductName': 'Microsoft® Windows® Operating System',
            'ProductVersion': '10.0.19041.1234',
        },
        'microsoft_defender': {
            'CompanyName': 'Microsoft Corporation',
            'FileDescription': 'Windows Defender Service',
            'FileVersion': '4.18.2203.5',
            'InternalName': 'MsMpEng.exe',
            'LegalCopyright': '© Microsoft Corporation. All rights reserved.',
            'OriginalFilename': 'MsMpEng.exe',
            'ProductName': 'Microsoft Defender Antivirus',
            'ProductVersion': '4.18.2203.5',
        },
        'adobe_updater': {
            'CompanyName': 'Adobe Inc.',
            'FileDescription': 'Adobe Updater',
            'FileVersion': '22.3.1.2',
            'InternalName': 'AdobeUpdateService.exe',
            'LegalCopyright': '© 1984-2023 Adobe Inc. All rights reserved.',
            'OriginalFilename': 'AdobeUpdateService.exe',
            'ProductName': 'Adobe Creative Cloud',
            'ProductVersion': '22.3.1.2',
        },
        'chrome_updater': {
            'CompanyName': 'Google LLC',
            'FileDescription': 'Google Update Service',
            'FileVersion': '1.3.36.372',
            'InternalName': 'GoogleUpdate.exe',
            'LegalCopyright': '© 2023 Google LLC. All rights reserved.',
            'OriginalFilename': 'GoogleUpdate.exe',
            'ProductName': 'Google Update',
            'ProductVersion': '1.3.36.372',
        },
        'nvidia_driver': {
            'CompanyName': 'NVIDIA Corporation',
            'FileDescription': 'NVIDIA Display Driver Service',
            'FileVersion': '31.0.15.3165',
            'InternalName': 'nvdisplay.container.exe',
            'LegalCopyright': '© 2023 NVIDIA Corporation. All rights reserved.',
            'OriginalFilename': 'nvdisplay.container.exe',
            'ProductName': 'NVIDIA Graphics Driver',
            'ProductVersion': '531.68',
        },
        'generic_system': {
            'CompanyName': 'System Software Inc.',
            'FileDescription': 'System Configuration Manager',
            'FileVersion': '1.0.0.0',
            'InternalName': 'sysconfigmgr.exe',
            'LegalCopyright': '© 2023 System Software Inc.',
            'OriginalFilename': 'sysconfigmgr.exe',
            'ProductName': 'System Configuration Manager',
            'ProductVersion': '1.0.0.0',
        }
    }

    def __init__(self):
        self.platform = sys.platform

    def generate_version_file(self, template: str, output_dir=None) -> str:
        """
        Generate a PyInstaller --version-file for Windows PE metadata.

        Called at build time so the version info is baked into the .exe by
        PyInstaller itself — no rcedit or post-build tool needed.

        Args:
            template: Template name from TEMPLATES
            output_dir: Directory for the version file (default: builder/)

        Returns:
            Path to the generated version file, or None on error
        """
        if template not in self.TEMPLATES:
            print(f"[!] Unknown template: {template}")
            return None

        metadata = self.TEMPLATES[template]

        try:
            from pathlib import Path as _Path
            out_dir = _Path(output_dir) if output_dir else _Path(__file__).parent
            version_file = out_dir / 'version_info.txt'
            self._write_version_file(version_file, metadata)
            return str(version_file)
        except Exception as e:
            print(f"[!] Could not generate version file: {e}")
            return None

    def apply_metadata(self, binary_path: str, template: str = 'microsoft_update') -> bool:
        """
        Apply metadata template to binary

        Args:
            binary_path: Path to binary file
            template: Template name from TEMPLATES

        Returns:
            Success status
        """
        if not os.path.exists(binary_path):
            print(f"[!] Binary not found: {binary_path}")
            return False

        if template not in self.TEMPLATES:
            print(f"[!] Unknown template: {template}")
            print(f"[*] Available: {', '.join(self.TEMPLATES.keys())}")
            return False

        metadata = self.TEMPLATES[template]

        if self.platform == 'win32':
            return self._apply_windows_metadata(binary_path, metadata)
        elif self.platform == 'darwin':
            return self._apply_macos_metadata(binary_path, metadata)
        else:
            # Linux doesn't have native version info like Windows
            print(f"[*] Metadata spoofing not applicable on {self.platform}")
            return True

    def _apply_windows_metadata(self, binary_path: str, metadata: Dict) -> bool:
        """
        Apply metadata to a Windows PE binary post-build.

        Prefers rcedit if available. Otherwise advises using --version-file at
        build time (which is more reliable and does not require extra tools).
        """
        try:
            if self._check_rcedit_available():
                return self._apply_with_rcedit(binary_path, metadata)

            # Fallback: generate version file for the next build
            version_file = self._write_version_file(Path('builder/version_info.txt'), metadata)
            print(f"[!] rcedit not found — metadata cannot be applied to an existing binary.")
            print(f"[*] For new builds, add this to your PyInstaller command:")
            print(f"    --version-file={version_file}")
            print(f"[*] Or install rcedit: npm install -g rcedit")
            return False

        except Exception as e:
            print(f"[!] Metadata application failed: {e}")
            return False

    @staticmethod
    def _parse_version_tuple(version_str: str) -> tuple:
        """Parse 'A.B.C.D' string into a 4-tuple of ints for FixedFileInfo"""
        parts = version_str.split('.')
        padded = (parts + ['0', '0', '0', '0'])[:4]
        return tuple(int(p) if p.isdigit() else 0 for p in padded)

    def _write_version_file(self, path, metadata: Dict) -> str:
        """Write a PyInstaller version file using the template's actual values"""
        file_ver = self._parse_version_tuple(metadata.get('FileVersion', '1.0.0.0'))
        prod_ver = self._parse_version_tuple(metadata.get('ProductVersion', '1.0.0.0'))

        content = f'''VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={file_ver},
    prodvers={prod_ver},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'{metadata.get("CompanyName", "")}'),
        StringStruct(u'FileDescription', u'{metadata.get("FileDescription", "")}'),
        StringStruct(u'FileVersion', u'{metadata.get("FileVersion", "")}'),
        StringStruct(u'InternalName', u'{metadata.get("InternalName", "")}'),
        StringStruct(u'LegalCopyright', u'{metadata.get("LegalCopyright", "")}'),
        StringStruct(u'OriginalFilename', u'{metadata.get("OriginalFilename", "")}'),
        StringStruct(u'ProductName', u'{metadata.get("ProductName", "")}'),
        StringStruct(u'ProductVersion', u'{metadata.get("ProductVersion", "")}')]
      )
      ]
    ),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return str(path)

    def _check_rcedit_available(self) -> bool:
        """Check if rcedit is installed"""
        try:
            subprocess.run(['rcedit', '--help'],
                         capture_output=True,
                         check=False)
            return True
        except FileNotFoundError:
            return False

    def _apply_with_rcedit(self, binary_path: str, metadata: Dict) -> bool:
        """Apply metadata using rcedit tool"""
        try:
            commands = [
                ['rcedit', binary_path, '--set-version-string', 'CompanyName', metadata['CompanyName']],
                ['rcedit', binary_path, '--set-version-string', 'FileDescription', metadata['FileDescription']],
                ['rcedit', binary_path, '--set-version-string', 'FileVersion', metadata['FileVersion']],
                ['rcedit', binary_path, '--set-version-string', 'InternalName', metadata['InternalName']],
                ['rcedit', binary_path, '--set-version-string', 'LegalCopyright', metadata['LegalCopyright']],
                ['rcedit', binary_path, '--set-version-string', 'OriginalFilename', metadata['OriginalFilename']],
                ['rcedit', binary_path, '--set-version-string', 'ProductName', metadata['ProductName']],
                ['rcedit', binary_path, '--set-version-string', 'ProductVersion', metadata['ProductVersion']],
            ]

            for cmd in commands:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    print(f"[!] rcedit failed: {result.stderr}")
                    return False

            print(f"[+] Metadata applied successfully to {binary_path}")
            return True

        except Exception as e:
            print(f"[!] rcedit execution failed: {e}")
            return False

    def _apply_macos_metadata(self, binary_path: str, metadata: Dict) -> bool:
        """Apply metadata to macOS binary"""
        try:
            # macOS uses Info.plist for metadata
            # This is typically in an .app bundle

            print(f"[*] macOS metadata spoofing:")
            print(f"[*] Create Info.plist with spoofed values")

            plist_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>{metadata.get('ProductName', 'Application')}</string>
    <key>CFBundleDisplayName</key>
    <string>{metadata.get('ProductName', 'Application')}</string>
    <key>CFBundleIdentifier</key>
    <string>com.{metadata.get('CompanyName', 'company').lower().replace(' ', '')}.app</string>
    <key>CFBundleVersion</key>
    <string>{metadata.get('FileVersion', '1.0.0')}</string>
    <key>CFBundleShortVersionString</key>
    <string>{metadata.get('ProductVersion', '1.0.0')}</string>
    <key>NSHumanReadableCopyright</key>
    <string>{metadata.get('LegalCopyright', '')}</string>
</dict>
</plist>'''

            plist_file = Path('builder/Info.plist')
            with open(plist_file, 'w') as f:
                f.write(plist_content)

            print(f"[+] Info.plist created: {plist_file}")
            print(f"[*] Include this in .app bundle during build")

            return True

        except Exception as e:
            print(f"[!] macOS metadata creation failed: {e}")
            return False


class Timestomping:
    """Modify file timestamps to appear older/legitimate"""

    @staticmethod
    def stomp_old(file_path: str, days_old: int = 365) -> bool:
        """
        Make file appear older than it is

        Args:
            file_path: Path to file
            days_old: How many days in the past (default: 1 year)
        """
        try:
            from datetime import datetime, timedelta

            if not os.path.exists(file_path):
                print(f"[!] File not found: {file_path}")
                return False

            # Calculate old timestamp
            old_date = datetime.now() - timedelta(days=days_old)
            old_timestamp = old_date.timestamp()

            # Set both access and modification time
            os.utime(file_path, (old_timestamp, old_timestamp))

            print(f"[+] Timestomped: {file_path}")
            print(f"[*] File now appears to be from: {old_date.strftime('%Y-%m-%d')}")

            return True

        except Exception as e:
            print(f"[!] Timestomping failed: {e}")
            return False

    @staticmethod
    def match_file(target_file: str, reference_file: str) -> bool:
        """
        Copy timestamps from reference file to target

        Useful to match legitimate system files
        """
        try:
            if not os.path.exists(reference_file):
                print(f"[!] Reference file not found: {reference_file}")
                return False

            if not os.path.exists(target_file):
                print(f"[!] Target file not found: {target_file}")
                return False

            # Get reference timestamps
            stat_info = os.stat(reference_file)
            atime = stat_info.st_atime
            mtime = stat_info.st_mtime

            # Apply to target
            os.utime(target_file, (atime, mtime))

            print(f"[+] Timestamps copied from {reference_file} to {target_file}")

            return True

        except Exception as e:
            print(f"[!] Timestamp matching failed: {e}")
            return False

    @staticmethod
    def match_windows_install(file_path: str) -> bool:
        """Make file appear to be installed with Windows"""
        try:
            # Typical Windows install date
            from datetime import datetime

            # Windows 10 release date: July 29, 2015
            windows_date = datetime(2015, 7, 29, 10, 0, 0)
            timestamp = windows_date.timestamp()

            os.utime(file_path, (timestamp, timestamp))

            print(f"[+] Timestomped to match Windows install date: {windows_date}")

            return True

        except Exception as e:
            print(f"[!] Timestomping failed: {e}")
            return False


# CLI Interface
if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(
        description='Metadata Spoofing - Make binaries look legitimate'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Metadata command
    metadata_parser = subparsers.add_parser('metadata', help='Apply metadata template')
    metadata_parser.add_argument('binary', help='Binary file path')
    metadata_parser.add_argument('--template', default='microsoft_update',
                                 choices=list(MetadataSpoofing.TEMPLATES.keys()),
                                 help='Metadata template')

    # List templates command
    subparsers.add_parser('list-templates', help='List available metadata templates')

    # Timestomp command
    stomp_parser = subparsers.add_parser('timestomp', help='Modify file timestamps')
    stomp_parser.add_argument('file', help='File to timestomp')
    stomp_parser.add_argument('--days-old', type=int, default=365,
                             help='Days in the past (default: 365)')
    stomp_parser.add_argument('--match-file', help='Copy timestamps from this file')
    stomp_parser.add_argument('--windows-install', action='store_true',
                             help='Match Windows install date')

    args = parser.parse_args()

    if args.command == 'metadata':
        spoofer = MetadataSpoofing()
        spoofer.apply_metadata(args.binary, args.template)

    elif args.command == 'list-templates':
        print("\n=== Available Metadata Templates ===\n")
        for name, data in MetadataSpoofing.TEMPLATES.items():
            print(f"📋 {name}")
            print(f"   Company: {data['CompanyName']}")
            print(f"   Product: {data['ProductName']}")
            print(f"   Description: {data['FileDescription']}")
            print()

    elif args.command == 'timestomp':
        if args.match_file:
            Timestomping.match_file(args.file, args.match_file)
        elif args.windows_install:
            Timestomping.match_windows_install(args.file)
        else:
            Timestomping.stomp_old(args.file, args.days_old)

    else:
        parser.print_help()
