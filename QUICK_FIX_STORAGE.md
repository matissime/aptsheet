# Quick Fix: Drive Storage Full

## Problem
Agent can't create new sheets because Google Drive quota exceeded.

## Solution: Use Single-Sheet Mode

Modify the system to use only the master sheet (no per-agent sheets).

### Step 1: Update Configuration

Edit `common/config.py`:

```python
# Add this setting
USE_SINGLE_SHEET_MODE = True  # Don't create per-agent sheets
```

### Step 2: Update Master Sheet Structure

The master sheet will have additional tabs for each agent:
- Sheet1: Agent Registry (existing)
- Agent_abc123_data: Data for agent abc123
- Agent_abc123_tasks: Tasks for agent abc123
- Agent_abc123_heartbeat: Heartbeats for agent abc123

### Step 3: Modify Registration

The agent will:
1. Register in main registry (Sheet1)
2. Create tabs in the SAME master sheet (no new files)
3. Use those tabs for communication

### Benefits
- ✅ No additional storage needed
- ✅ All data in one place
- ✅ Easier to manage
- ✅ Same functionality

### Drawback
- All agents share one spreadsheet (fine for small deployments)

## Quick Workaround (Right Now)

### Manually Create Agent Sheet

1. **Create a new sheet manually:**
   - Go to: https://docs.google.com/spreadsheets/create
   - Name it: `Agent_test01`
   - Share with service account: `YOUR_SERVICE_ACCOUNT@YOUR_PROJECT_ID.iam.gserviceaccount.com` (Editor)
   - Copy the sheet ID from URL

2. **Create agent state file manually:**

```bash
cat > /tmp/aptsheet_agent_state.json <<'EOF'
{
    "agent_id": "test-agent-001",
    "sheet_id": "YOUR_MANUALLY_CREATED_SHEET_ID",
    "registered": true
}
EOF
```

3. **Set up the sheet tabs:**
   - Create 3 tabs in the new sheet:
     - `Exfiltration` (columns: Timestamp, Session_ID, Chunk_Index, Total_Chunks, Payload, Data_Type)
     - `Tasks` (columns: Task_ID, Command, Args, Status, Created, Updated, Result)
     - `Heartbeat` (columns: Timestamp, Status, CPU, Memory, Network)

4. **Run agent:**

```bash
export APTSHEET_AGENT_STATE=/tmp/aptsheet_agent_state.json
python3 run_agent.py
```

## Better Solution: Increase Storage

### Free Options

1. **Clean up Drive:**
   - Delete old files
   - Empty trash
   - Remove large Gmail attachments

2. **Use different Google account:**
   - Create new GCP project with new account
   - New service accounts
   - Fresh 15 GB quota

3. **Google One (Paid):**
   - 100 GB: $1.99/month
   - More space for projects

## Alternative: Use Existing Sheet with Tabs

Let me create a version that uses tabs in the master sheet instead of new sheets...
