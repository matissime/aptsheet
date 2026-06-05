"""
Agent session management
Tracks individual agent state and communication
"""
from pathlib import Path
import sys

# Ensure project root is in path
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from common.config import C2_CREDENTIALS
from common.sheet_manager import AgentSheetManager


class AgentSession:
    """Represents a single agent's session"""

    def __init__(self, agent_id: str, sheet_id: str, hostname: str, os_info: str, first_seen: str):
        self.agent_id = agent_id
        self.sheet_id = sheet_id
        self.hostname = hostname
        self.os_info = os_info
        self.first_seen = first_seen
        self.last_seen = first_seen
        self.status = 'active'

        # Sheet manager for this agent
        self.sheet_manager = AgentSheetManager(C2_CREDENTIALS, sheet_id)

        # Track exfiltration sessions
        self.exfil_sessions = {}

    def update_last_seen(self, timestamp: str):
        """Update last activity timestamp"""
        self.last_seen = timestamp

    def get_exfil_data(self) -> list:
        """Fetch exfiltration data from agent's sheet"""
        return self.sheet_manager.get_exfil_data()

    def get_heartbeats(self, limit: int = 10) -> list:
        """Get recent heartbeats"""
        return self.sheet_manager.get_heartbeats(limit)

    def create_task(self, task_id: str, command: str, args: str, timestamp: str):
        """Create a task for this agent"""
        self.sheet_manager.create_task(task_id, command, args, timestamp)

    def get_all_tasks(self) -> list:
        """Get all tasks for this agent"""
        return self.sheet_manager.get_all_records(self.sheet_id, 'Tasks')

    def __repr__(self):
        return f"AgentSession(id={self.agent_id[:8]}, hostname={self.hostname}, status={self.status})"
