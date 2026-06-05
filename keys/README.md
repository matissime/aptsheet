# Credentials Directory

Place your Google Cloud service account JSON files here.

## Required Files

1. `agent_service_account.json` - For agent (infected machine) access
2. `c2_service_account.json` - For C2 server (operator) access

## How to Obtain

See [SETUP.md](../SETUP.md) Section 1 for complete instructions.

### Quick Steps:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project
3. Enable Google Sheets API
4. Create two service accounts:
   - `aptsheet-agent` (limited access)
   - `aptsheet-c2` (full access)
5. Download JSON keys for each
6. Place them in this directory
7. Share your master Google Sheet with both service account emails

## Security

⚠️ **These files are automatically git-ignored**

- Never commit these files
- Keep them secure with restrictive permissions:
  ```bash
  chmod 600 *.json
  ```
- Rotate keys regularly
- Use separate service accounts for agent vs C2

## Alternative Configuration

You can place credentials elsewhere and use environment variables:

```bash
export APTSHEET_AGENT_CREDS='/path/to/agent.json'
export APTSHEET_C2_CREDS='/path/to/c2.json'
```

Or edit `common/config.py` directly.
