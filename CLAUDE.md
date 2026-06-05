# AptSheet — Claude Code Instructions

## Project Context

This is an **educational security research project** building a C2 (Command & Control) framework that uses Google Sheets as a covert communication channel. This is authorized research for learning offensive security techniques.

**Team:**
- **Matisse** (infrastructure): GCP setup, service accounts, API quotas, integration
- **Maria** (C2 server): Monitoring sheets, file reconstruction, command interface
- **Johannes** (agent): Endpoint implant with exfiltration, obfuscation, jitter

## Architecture Overview

```
Agent (agent/) → Google Sheets API → C2 Server (server/)
```

1. **Agent** exfiltrates files by chunking them into Google Sheets cells
2. **Master sheet** (planned) where agents register their unique ID + dedicated sheet
3. **Per-agent sheets** (planned) for bi-directional communication
4. **C2 Server** monitors sheets, reconstructs files, sends commands

## Current Implementation Status

### ✅ Completed
- Agent chunking/encoding in [mission.py](agent/mission.py)
- C2 file reconstruction in [c2_server_google.py](server/c2_server_google.py)
- Jitter implementation (3-7s random delays)
- Google Sheets API integration

### ⏳ To Implement
- Master registration sheet system
- Per-agent sheet allocation
- Bi-directional command system (C2 → agent)
- CLI/WebUI management interface
- Code obfuscation layer

## Code Style & Conventions

- **Language**: Python 3.8+
- **Comments**: French is acceptable (team preference)
- **Chunking**: 5KB per cell (5000 char limit)
- **Encoding**: Base64 for binary-safe transmission
- **Sheet columns**: `Timestamp | Session_ID | Chunk_Index | Total_Chunks | Payload`

## Critical Security Rules

1. **Never commit credentials**: All `*.json` files are git-ignored
2. **Service account keys** must stay out of version control
3. **Minimal permissions**: Service accounts should only have Sheets API access
4. **Rate limiting**: Stay within Google API quotas (100 req/100s)

## File Organization

```
agent/          → Johannes's agent code
server/             → Maria's C2 server code
reconstructed/         → Output dir for recovered files (git-ignored)
keys/           → Service account keys (git-ignored, not in repo)
```

## Testing Workflow

1. **Agent test**: Run `mission.py` to exfiltrate a test file
2. **C2 test**: Run `c2_server_google.py` to retrieve and reconstruct
3. **Verify**: Check `reconstructed/` output matches original file

## API Configuration

- **Service account file**: Must be named in code (`SERVICE_ACCOUNT_FILE` variable)
- **Sheet ID**: Extract from Google Sheet URL: `https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit`
- **Sharing**: Service account email must have Editor access to the sheet

## Detection Evasion Features

- **Jitter**: Random delays prevent fixed-interval patterns
- **Chunking**: Avoids single large suspicious uploads
- **Legitimate API**: Traffic looks like normal Google Sheets usage

## When Adding Features

- **Agent changes** → Test with small files first
- **C2 changes** → Verify chunk ordering and completeness checks
- **Infrastructure** → Monitor GCP quotas and logs

## Dependencies

```bash
pip install gspread google-auth google-api-python-client
```

## Known Limitations

- Current implementation uses a single shared sheet (not scalable)
- No agent registration system yet
- No command tasking from C2 → agent
- No obfuscation layer yet

## Next Priority Items

1. Implement master registration sheet
2. Auto-create per-agent sheets on first beacon
3. Add command channel (C2 writes tasks, agent reads them)
4. Build CLI interface for operator
