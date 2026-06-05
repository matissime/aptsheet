#!/usr/bin/env python3
"""
Local database for C2 server state caching
Reduces Google Sheets API calls by storing data locally
"""
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import threading


class C2Database:
    """SQLite database for caching C2 state"""

    def __init__(self, db_path: str = "c2_state.db"):
        self.db_path = Path(__file__).parent.parent / db_path
        self.lock = threading.Lock()
        self._init_database()

    def _init_database(self):
        """Initialize database schema"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Agents table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agents (
                    agent_id TEXT PRIMARY KEY,
                    sa_email TEXT,
                    sheet_id TEXT,
                    hostname TEXT,
                    os_info TEXT,
                    first_seen TEXT,
                    last_beacon TEXT,
                    status TEXT,
                    cpu_percent REAL DEFAULT 0.0,
                    memory_percent REAL DEFAULT 0.0,
                    network_active INTEGER DEFAULT 1,
                    updated_at TEXT
                )
            """)

            # Tasks table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    agent_id TEXT,
                    command TEXT,
                    args TEXT,
                    status TEXT,
                    created TEXT,
                    updated TEXT,
                    result TEXT,
                    FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
                )
            """)

            # Exfiltration sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS exfil_sessions (
                    session_id TEXT PRIMARY KEY,
                    agent_id TEXT,
                    data_type TEXT,
                    chunks_received INTEGER DEFAULT 0,
                    total_chunks INTEGER,
                    complete INTEGER DEFAULT 0,
                    first_chunk_time TEXT,
                    last_chunk_time TEXT,
                    FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
                )
            """)

            # Server stats table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS server_stats (
                    id INTEGER PRIMARY KEY,
                    started_at TEXT,
                    total_agents INTEGER DEFAULT 0,
                    active_agents INTEGER DEFAULT 0,
                    total_tasks INTEGER DEFAULT 0,
                    completed_tasks INTEGER DEFAULT 0,
                    api_calls_today INTEGER DEFAULT 0,
                    last_api_call TEXT
                )
            """)

            # Insert default stats if not exists
            cursor.execute("SELECT COUNT(*) FROM server_stats")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO server_stats (started_at, total_agents, active_agents, total_tasks, completed_tasks, api_calls_today)
                    VALUES (?, 0, 0, 0, 0, 0)
                """, (datetime.now().isoformat(),))

            conn.commit()

    def upsert_agent(self, agent_data: Dict):
        """Insert or update agent data"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO agents
                    (agent_id, sa_email, sheet_id, hostname, os_info, first_seen, last_beacon, status, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    agent_data.get('Agent_ID'),
                    agent_data.get('SA_Email'),
                    agent_data.get('Sheet_ID'),
                    agent_data.get('Hostname'),
                    agent_data.get('OS'),
                    agent_data.get('First_Seen'),
                    agent_data.get('Last_Beacon'),
                    agent_data.get('Status'),
                    datetime.now().isoformat()
                ))
                conn.commit()

    def update_agent_heartbeat(self, agent_id: str, cpu: float, memory: float, network: bool):
        """Update agent heartbeat data"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE agents
                    SET cpu_percent = ?, memory_percent = ?, network_active = ?,
                        last_beacon = ?, updated_at = ?
                    WHERE agent_id = ?
                """, (cpu, memory, 1 if network else 0, datetime.now().isoformat(),
                      datetime.now().isoformat(), agent_id))
                conn.commit()

    def get_all_agents(self) -> List[Dict]:
        """Get all agents"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM agents ORDER BY last_beacon DESC")
                return [dict(row) for row in cursor.fetchall()]

    def get_agent(self, agent_id: str) -> Optional[Dict]:
        """Get single agent"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM agents WHERE agent_id = ? OR agent_id LIKE ?",
                             (agent_id, f"{agent_id}%"))
                row = cursor.fetchone()
                return dict(row) if row else None

    def upsert_task(self, task_data: Dict):
        """Insert or update task"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO tasks
                    (task_id, agent_id, command, args, status, created, updated, result)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    task_data.get('Task_ID'),
                    task_data.get('agent_id'),
                    task_data.get('Command'),
                    task_data.get('Args', ''),
                    task_data.get('Status'),
                    task_data.get('Created'),
                    task_data.get('Updated'),
                    task_data.get('Result', '')
                ))
                conn.commit()

    def get_agent_tasks(self, agent_id: str, limit: int = 20) -> List[Dict]:
        """Get tasks for agent"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM tasks
                    WHERE agent_id = ? OR agent_id LIKE ?
                    ORDER BY created DESC
                    LIMIT ?
                """, (agent_id, f"{agent_id}%", limit))
                return [dict(row) for row in cursor.fetchall()]

    def get_task(self, task_id: str) -> Optional[Dict]:
        """Get single task"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,))
                row = cursor.fetchone()
                return dict(row) if row else None

    def update_exfil_session(self, session_id: str, agent_id: str, data_type: str,
                            chunks_received: int, total_chunks: int, complete: bool):
        """Update exfiltration session"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO exfil_sessions
                    (session_id, agent_id, data_type, chunks_received, total_chunks, complete,
                     first_chunk_time, last_chunk_time)
                    VALUES (?, ?, ?, ?, ?, ?,
                            COALESCE((SELECT first_chunk_time FROM exfil_sessions WHERE session_id = ?), ?),
                            ?)
                """, (session_id, agent_id, data_type, chunks_received, total_chunks,
                      1 if complete else 0, session_id, datetime.now().isoformat(),
                      datetime.now().isoformat()))
                conn.commit()

    def get_exfil_sessions(self, agent_id: str = None) -> List[Dict]:
        """Get exfiltration sessions"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                if agent_id:
                    cursor.execute("""
                        SELECT * FROM exfil_sessions
                        WHERE agent_id = ? OR agent_id LIKE ?
                        ORDER BY last_chunk_time DESC
                    """, (agent_id, f"{agent_id}%"))
                else:
                    cursor.execute("SELECT * FROM exfil_sessions ORDER BY last_chunk_time DESC")
                return [dict(row) for row in cursor.fetchall()]

    def increment_api_call(self):
        """Increment API call counter"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE server_stats
                    SET api_calls_today = api_calls_today + 1,
                        last_api_call = ?
                    WHERE id = 1
                """, (datetime.now().isoformat(),))
                conn.commit()

    def get_stats(self) -> Dict:
        """Get server statistics"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                # Server stats
                cursor.execute("SELECT * FROM server_stats WHERE id = 1")
                stats = dict(cursor.fetchone())

                # Count active agents
                cursor.execute("SELECT COUNT(*) as count FROM agents WHERE status = 'active' OR status = 'registered'")
                stats['active_agents'] = cursor.fetchone()['count']

                # Count total agents
                cursor.execute("SELECT COUNT(*) as count FROM agents")
                stats['total_agents'] = cursor.fetchone()['count']

                # Count total tasks
                cursor.execute("SELECT COUNT(*) as count FROM tasks")
                stats['total_tasks'] = cursor.fetchone()['count']

                # Count completed tasks
                cursor.execute("SELECT COUNT(*) as count FROM tasks WHERE status = 'completed'")
                stats['completed_tasks'] = cursor.fetchone()['count']

                return stats

    def reset_daily_api_counter(self):
        """Reset daily API call counter"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE server_stats SET api_calls_today = 0 WHERE id = 1")
                conn.commit()
