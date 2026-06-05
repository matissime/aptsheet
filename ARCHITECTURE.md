# AptSheet Architecture

## Overview

```
┌──────────────────────────────────────────────────────────────────────────┐
│                           GOOGLE SHEETS LAYER                             │
│                                                                            │
│  ┌─────────────────────────────────────────────────────────────────────┐ │
│  │                    MASTER REGISTRATION SHEET                         │ │
│  │  Columns: Agent_ID | Sheet_ID | Hostname | OS | First_Seen | Status │ │
│  └─────────────────────────────────────────────────────────────────────┘ │
│                                    │                                       │
│                          ┌─────────┴──────────┐                           │
│                          ▼                    ▼                           │
│              ┌──────────────────┐  ┌──────────────────┐                  │
│              │  Agent Sheet #1  │  │  Agent Sheet #2  │  ...             │
│              │  (Dedicated C2)  │  │  (Dedicated C2)  │                  │
│              └──────────────────┘  └──────────────────┘                  │
│                                                                            │
└──────────────────────────────────────────────────────────────────────────┘
                 ▲                                        ▲
                 │ Write/Read                   Read/Write│
                 │                                        │
    ┌────────────┴─────────┐              ┌──────────────┴─────────────┐
    │   AGENT (Implant)    │              │    C2 SERVER (Operator)    │
    │   agent/      │              │    server/              │
    └──────────────────────┘              └────────────────────────────┘
```

## Component Breakdown

### 1. Master Registration Sheet
**Purpose:** Central registry where all agents check in

**Columns:**
- `Agent_ID`: Unique identifier (UUID)
- `Sheet_ID`: Dedicated Google Sheet ID for this agent
- `Hostname`: Infected machine hostname
- `OS`: Operating system info
- `First_Seen`: Initial registration timestamp
- `Last_Beacon`: Last activity timestamp
- `Status`: active/dormant/compromised

**Access:**
- Agents: Write-only (register themselves)
- C2 Server: Read-only (discover new agents)

### 2. Per-Agent Sheet
**Purpose:** Dedicated communication channel for each infected machine

**Tabs:**
1. **Exfil** (Agent → C2):
   - `Timestamp | Session_ID | Chunk_Index | Total_Chunks | Payload | Type`
   - Type: file_chunk, screenshot, keylog, etc.

2. **Tasks** (C2 → Agent):
   - `Task_ID | Command | Args | Status | Timestamp | Result`
   - Status: pending/running/completed/failed

3. **Heartbeat** (Agent → C2):
   - `Timestamp | Status | CPU | Memory | Network`

**Access:**
- Agent: Read/Write on own sheet
- C2 Server: Read/Write on all agent sheets

### 3. Agent (agent/)
**Files:**
- `config.py`: Shared configuration
- `agent.py`: Main agent loop
- `registration.py`: Auto-registration with master sheet
- `exfiltration.py`: File chunking and upload
- `tasking.py`: Command polling and execution
- `obfuscation.py`: Anti-detection techniques
- `utils.py`: Helpers (jitter, encoding, etc.)

**Workflow:**
1. Check if registered (local state file)
2. If not: Register with master sheet → Get dedicated sheet ID
3. Start main loop:
   - Poll Tasks tab for commands
   - Execute commands
   - Report results
   - Send heartbeat
   - Exfiltrate discovered files

### 4. C2 Server (server/)
**Files:**
- `config.py`: Shared configuration
- `c2_server.py`: Main C2 daemon
- `registration_monitor.py`: Watch master sheet for new agents
- `agent_manager.py`: Track and communicate with agents
- `file_reconstructor.py`: Reassemble chunked files
- `cli.py`: Operator command-line interface
- `utils.py`: Helpers (sheet access, logging, etc.)

**Workflow:**
1. Monitor master registration sheet for new agents
2. For each agent:
   - Create agent session object
   - Monitor their dedicated sheet
   - Reconstruct exfiltrated files
   - Send tasking commands
3. CLI interface for operator:
   - List agents
   - Task agents
   - Retrieve files
   - View heartbeats

## Data Flow Examples

### Agent Registration
```
1. Agent starts → Generates UUID
2. Agent creates new Google Sheet via API
3. Agent writes to Master Sheet: [UUID, NewSheetID, Hostname, OS, Now, active]
4. Agent saves Sheet_ID locally (persistent)
5. C2 discovers new row in Master Sheet
6. C2 adds agent to monitoring pool
```

### File Exfiltration
```
1. Agent finds target file
2. Agent chunks file (Base64, 5KB chunks)
3. Agent writes chunks to Exfil tab of dedicated sheet
4. C2 polls Exfil tab, sees new session_id
5. C2 waits for all chunks
6. C2 reconstructs file → saves to reconstructed/
```

### Command Tasking
```
1. Operator uses CLI: task <agent_id> download /etc/passwd
2. C2 writes to Tasks tab: [task_uuid, download, /etc/passwd, pending, now, null]
3. Agent polls Tasks tab → sees pending task
4. Agent executes → uploads result chunks to Exfil tab
5. Agent updates task: status=completed, result=session_id
6. C2 sees completed task → reconstructs result file
```

## Security Considerations

### Agent Side
- No credentials stored (uses service account with limited scope)
- Jitter: 3-7s random delays
- Rate limiting: respect API quotas
- Obfuscation: code packing/encoding (future)
- Persistence: hidden registry/cron (future)

### C2 Server Side
- Service account with read-all access
- Logging: all agent activity
- File integrity checks (hash verification)
- Operator authentication (future)

### Infrastructure
- Service accounts with minimal scopes
- Separate accounts for agent vs C2
- Sheet permissions: Agent can't see master sheet list
- API quota monitoring

## Scaling Considerations

- **Master sheet**: 10M cells limit = ~100k agents
- **Per-agent sheet**: 10M cells = large exfil capacity
- **API quotas**: 100 req/100s = ~60 agents with 10s polling
- **Solution**: Use multiple master sheets or batch requests

## Future Enhancements

- [ ] Web UI dashboard (Flask/FastAPI)
- [ ] Agent self-update mechanism
- [ ] Encrypted payloads (AES)
- [ ] Multi-stage deployment (dropper → implant)
- [ ] Process injection capabilities
- [ ] Screenshot/keylog modules
- [ ] Lateral movement tools
