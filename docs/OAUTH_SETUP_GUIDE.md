# OAuth 2.0 Setup Guide (No Domain Delegation Needed!)

## Why OAuth Instead of Service Account?

Service accounts have **0 GB Drive storage**. To create sheets automatically, we need to use YOUR user account credentials instead.

OAuth 2.0 lets you authorize the app to act on your behalf without needing domain-wide delegation.

## Quick Setup (3 Steps)

### Step 1: Create OAuth Client ID

1. Go to Google Cloud Console Credentials:
   ```
   https://console.cloud.google.com/apis/credentials?project=aptsheet-498507
   ```

2. Click **"+ CREATE CREDENTIALS"**

3. Select **"OAuth client ID"**

4. Configure OAuth consent screen (if prompted):
   - User Type: **External**
   - App name: **AptSheet C2**
   - User support email: **your-email@gmail.com**
   - Developer contact: **your-email@gmail.com**
   - Scopes: Add
     - `.../auth/spreadsheets`
     - `.../auth/drive`
   - Test users: Add **matisseamen@gmail.com**
   - Click **Save and Continue**

5. Back to "Create OAuth client ID":
   - Application type: **Desktop app**
   - Name: **AptSheet C2**
   - Click **CREATE**

6. **Download** the JSON file

7. **Save it as**:
   ```
   keys/client_secret.json
   ```

### Step 2: Run OAuth Setup

On your server:

```bash
# Install OAuth library
pip install google-auth-oauthlib

# Run setup
python3 setup_oauth.py
```

What happens:
1. Browser opens automatically
2. Login with your Google account (matisseamen@gmail.com)
3. Click "Allow" to grant permissions
4. Credentials saved to `keys/user_token.pickle`
5. Test sheet created in YOUR Drive
6. Setup complete!

### Step 3: Start the Server

```bash
./run.sh start-server
```

The server will now create sheets in YOUR Drive (15 GB available)!

## How It Works

```
┌─────────────────────────────────────────────────────────────┐
│ OLD WAY (Service Account)                                   │
│   Service Account → 0 GB storage → ❌ Can't create sheets   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ NEW WAY (OAuth User Credentials)                            │
│   Your Account → 15 GB storage → ✅ Creates sheets          │
│                                                              │
│   Flow:                                                      │
│   1. You authorize app (one time)                           │
│   2. App saves refresh token                                │
│   3. App uses YOUR credentials automatically                │
│   4. Sheets created in YOUR Drive                           │
└─────────────────────────────────────────────────────────────┘
```

## Benefits

✅ No domain-wide delegation needed
✅ No admin console access needed
✅ Works with personal Gmail accounts
✅ Uses YOUR 15 GB Drive quota
✅ Fully automatic after initial setup
✅ One-time authorization (credentials saved)

## Security

- **Token stored locally** in `keys/user_token.pickle`
- **Automatically refreshed** when expired
- **Only you have access** (your credentials, your server)
- **Can revoke anytime** at https://myaccount.google.com/permissions

## Troubleshooting

### "App isn't verified" warning

When authorizing, you may see:
```
This app isn't verified
This app hasn't been verified by Google yet
```

This is normal for development apps. Click:
1. **"Advanced"**
2. **"Go to AptSheet C2 (unsafe)"**

It's safe because it's YOUR app in YOUR project.

### Token expired

The app automatically refreshes tokens. If it fails:

```bash
# Re-run OAuth setup
python3 setup_oauth.py
```

### Want to revoke access?

1. Go to: https://myaccount.google.com/permissions
2. Find: "AptSheet C2"
3. Click: "Remove access"
4. Delete: `keys/user_token.pickle`

## Files Created

```
keys/
├── client_secret.json      # OAuth client credentials (download from GCP)
└── user_token.pickle       # Your user token (auto-created by setup)
```

**Both files are git-ignored** (already in `.gitignore`)

## Priority Order

The code now checks credentials in this order:

1. **OAuth user token** (`keys/user_token.pickle`) ← Preferred
2. **Service account with delegation** (if `DELEGATED_USER_EMAIL` set)
3. **Service account** (fallback, but won't be able to create sheets)

## Summary

This is the **recommended approach** for personal Gmail accounts:

| Method | Setup Complexity | Works? |
|--------|-----------------|--------|
| Service Account | Easy | ❌ 0 GB quota |
| Domain Delegation | Medium | ⚠️  Needs console access |
| OAuth User | Medium | ✅ Works perfectly |

OAuth gives you automatic sheet creation without any console access issues!
