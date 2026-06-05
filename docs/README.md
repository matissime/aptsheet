# AptSheet Documentation

Complete documentation for the AptSheet C2 Framework.

## 📚 Documentation Index

### Getting Started
- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide to get up and running
- **[SETUP.md](SETUP.md)** - Detailed setup instructions and configuration
- **[OAUTH_SETUP_GUIDE.md](OAUTH_SETUP_GUIDE.md)** - OAuth 2.0 setup for C2 server
- **[USAGE.md](USAGE.md)** - How to use the C2 framework

### Guides
- **[BUILDER_GUIDE.md](BUILDER_GUIDE.md)** - Building and compiling agents
- **[STEALTH_GUIDE.md](STEALTH_GUIDE.md)** - Stealth features and evasion techniques
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions

### Technical Documentation
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[C2_ARCHITECTURE.md](C2_ARCHITECTURE.md)** - C2 server architecture details

### Archive
- **[archive/](archive/)** - Older documentation and historical references

## 🚀 Quick Navigation

**First time?** Start with [QUICKSTART.md](QUICKSTART.md)

**Setting up?** See [SETUP.md](SETUP.md)

**Building agents?** Check [BUILDER_GUIDE.md](BUILDER_GUIDE.md)

**Need help?** Look at [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

## 📖 Documentation Structure

```
docs/
├── README.md                  # This file - documentation index
├── QUICKSTART.md              # Getting started quickly
├── SETUP.md                   # Detailed setup guide
├── OAUTH_SETUP_GUIDE.md       # OAuth 2.0 setup (NEW)
├── USAGE.md                   # Usage instructions
├── ARCHITECTURE.md            # Technical architecture
├── C2_ARCHITECTURE.md         # C2 server architecture
├── BUILDER_GUIDE.md           # Agent building guide
├── STEALTH_GUIDE.md           # Stealth features
├── TROUBLESHOOTING.md         # Common problems
├── BUILD_TEST.md              # Build testing
├── ENHANCEMENTS.md            # Planned enhancements
├── FIX_DRIVE_QUOTA_ERROR.md   # Quota error resolution
├── PROJECT_STATUS.md          # Project status
├── QUICK_FIX_STORAGE.md       # Storage quick fixes
├── STEALTH_ADDITIONS.md       # Additional stealth features
└── ARCHITECTURE_VALIDATION.md # Architecture validation
```

## 🔧 Key Features Documented

### C2 Framework
- Google Sheets as covert communication channel
- Master sheet + per-agent sheet architecture
- Automatic agent registration
- Bi-directional tasking system

### Agent Capabilities
- File exfiltration (chunked, encoded)
- Command execution
- System information gathering
- Payload delivery via Google Sheets
- Self-update mechanism

### Builder System
- Cross-platform compilation (Windows, Linux, macOS)
- Code obfuscation (3 levels)
- Metadata spoofing
- Document embedding (PDF/DOCX)
- Timestomping

### Stealth Features
- Jitter (randomized delays)
- LOLBins (Living Off The Land binaries)
- Legitimate API traffic (Google Sheets)
- No direct IP/domain connections
- Obfuscated code

## 📝 Contributing to Docs

When adding new documentation:
1. Keep essential docs (README, CLAUDE.md) in project root
2. Place all other docs in `docs/` folder
3. Move outdated/duplicate docs to `docs/archive/`
4. Update this index file

## ⚠️ Security Notice

This is an **educational security research project**. All documentation and code is for authorized testing and learning purposes only.
