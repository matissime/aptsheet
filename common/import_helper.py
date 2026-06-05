"""
Import Helper - Standardized import setup for all modules
Ensures consistent Python path configuration across the project
"""
import sys
from pathlib import Path


def setup_project_path():
    """
    Add project root to Python path if not already present
    Call this at the top of every module to ensure imports work
    """
    # Get project root (parent of common/)
    project_root = str(Path(__file__).parent.parent)

    if project_root not in sys.path:
        sys.path.insert(0, project_root)


# Auto-setup when this module is imported
setup_project_path()
