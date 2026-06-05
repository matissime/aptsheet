# Fix: "Drive storage quota exceeded" Error (When It's Not Actually Full)

## Problem
Error says "Drive storage quota has been exceeded" but you have 3 GB / 15 GB used.

This is actually a **permissions error**, not a storage issue!

## Root Cause

The service account doesn't have permission to create files, or the **Google Drive API** is not enabled.

---

## Solution 1: Enable Google Drive API (Most Likely Fix)

### Steps:

1. **Go to Google Cloud Console:**
   ```
   https://console.cloud.google.com/apis/library/drive.googleapis.com
   ```

2. **Select your project:** `aptsheet-498507`

3. **Click ENABLE** button

4. **Wait 1-2 minutes** for propagation

5. **Try agent again:**
   ```bash
   python3 run_agent.py
   ```

---

## Solution 2: Check Service Account Permissions

The service account needs:
- ✅ Google Sheets API access (already working)
- ❌ Google Drive API access (missing - causes this error)

### Enable Drive API:

```bash
# Via gcloud CLI (if you have it)
gcloud services enable drive.googleapis.com --project=aptsheet-498507
```

**Or use the web console (link above)**

---

## Solution 3: Use Domain-Wide Delegation (Advanced)

If you're using Google Workspace, you might need domain-wide delegation.

**Skip this unless you're in a Workspace environment.**

---

## Solution 4: Create Sheet Manually (Workaround)

If you can't enable Drive API, create the agent sheet manually:

### Step 1: Create Sheet

1. Go to: https://docs.google.com/spreadsheets/create
2. Name it: `Agent_manual01`
3. Click **Share**
4. Add: `svc-354@aptsheet-498507.iam.gserviceaccount.com`
5. Set to: **Editor**
6. Copy sheet ID from URL

### Step 2: Add Tabs

Create these 3 tabs in the sheet:

**Tab 1: Exfiltration**
Headers: `Timestamp | Session_ID | Chunk_Index | Total_Chunks | Payload | Data_Type`

**Tab 2: Tasks**
Headers: `Task_ID | Command | Args | Status | Created | Updated | Result`

**Tab 3: Heartbeat**
Headers: `Timestamp | Status | CPU | Memory | Network`

### Step 3: Register Manually in Master Sheet

1. Open master sheet: https://docs.google.com/spreadsheets/d/1hI8dd_Mkn0d90uzi0cP_ih3D7IbrbK5P8cDNoxKfZ4U/edit
2. Add row:
   ```
   Agent_ID: manual-agent-001
   Sheet_ID: YOUR_SHEET_ID_FROM_STEP_1
   Hostname: srv-oteria
   OS: Linux 5.15.0
   First_Seen: 2026-06-05 16:00:00
   Last_Beacon: 2026-06-05 16:00:00
   Status: active
   ```

### Step 4: Create Agent State File

```bash
cat > /tmp/aptsheet_agent_state.json <<'EOF'
{
    "agent_id": "manual-agent-001",
    "sheet_id": "YOUR_SHEET_ID_FROM_STEP_1",
    "registered": true
}
EOF
```

### Step 5: Run Agent

```bash
export APTSHEET_AGENT_STATE=/tmp/aptsheet_agent_state.json
python3 run_agent.py
```

---

## Most Likely Fix

**Just enable Google Drive API:**

1. Go to: https://console.cloud.google.com/apis/library/drive.googleapis.com?project=aptsheet-498507
2. Click **ENABLE**
3. Wait 60 seconds
4. Run: `python3 run_agent.py`

✅ Should work!

---

## Why This Happens

The error message "quota exceeded" is misleading. Google returns this error when:
- Drive API is disabled
- Service account lacks Drive permissions
- API quota limits reached (but you'd need thousands of requests)

It's NOT about storage space (3 GB / 15 GB is fine).

---

## Verify Fix

```bash
# Run diagnostic
python3 diagnose.py

# Should show no errors now
```
