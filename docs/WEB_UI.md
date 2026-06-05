# AptSheet C2 - Web Terminal UI

## Overview

The AptSheet Web UI provides a **full-featured web-based terminal interface** that mirrors the exact functionality of the shell CLI. It includes real-time updates, agent management, task monitoring, and file browsing - all accessible from your browser.

## Features

### 🖥️ Interactive Terminal
- **Identical to shell CLI**: Same commands, same behavior
- **Real-time command execution**: WebSocket-based communication
- **Command history**: Use ↑/↓ arrows to navigate history
- **Auto-completion**: Tab completion for commands (planned)
- **Color-coded output**: Syntax highlighting for results
- **Task monitoring**: Live updates on running tasks

### 📊 Dashboard
- **Real-time statistics**: Agent count, task count, API calls
- **Visual metrics**: Clean, modern interface
- **Auto-refresh**: Updates every 10 seconds

### 🛰️ Agent Management
- **Sidebar agent list**: Quick agent selection
- **Agent details**: Full information per agent
- **Status indicators**: Visual status (active/registered/offline)
- **One-click selection**: Click to select agent

### 📋 Task Monitoring
- **Recent tasks**: View all tasks across agents
- **Status tracking**: Pending/completed/failed
- **Real-time updates**: Live task status changes
- **Result viewing**: Inline result display

### 📁 File Browser
- **Exfiltrated files**: Browse all reconstructed files
- **File details**: Size, timestamp, agent source
- **Direct download**: One-click download

## Installation

### Install Dependencies

```bash
pip install flask flask-socketio python-socketio gevent gevent-websocket
```

Or install all requirements:

```bash
pip install -r requirements.txt
```

### Verify Installation

```bash
python3 -c "import flask, flask_socketio" && echo "✅ Ready"
```

## Usage

### Start Web UI

**Option 1: Quick start script**
```bash
./start_webui.sh
```

**Option 2: Via run.sh**
```bash
./run.sh webui
```

**Option 3: Direct**
```bash
python3 server/web_ui.py
```

### Access Web UI

Once started, open your browser:

- **Local**: http://127.0.0.1:5000
- **Network**: http://YOUR_IP:5000 (accessible from other machines)

### Terminal Commands

The web terminal supports **all the same commands** as the shell CLI:

#### General Commands
```
agents              # List all registered agents
use <agent_id>      # Select an agent for interaction
back                # Deselect current agent
info                # Show detailed info about current agent
stats               # Show server statistics
clear               # Clear terminal screen
help                # Show help message
```

#### Agent Commands (require agent selection)
```
shell <command>     # Execute shell command on agent
download <path>     # Exfiltrate file from agent
sysinfo             # Get system information
screenshot          # Capture screenshot
ls <path>           # List directory contents
pwd                 # Get current working directory
keylog_start        # Start keylogger
keylog_stop         # Stop keylogger
keylog_dump         # Dump captured keystrokes
```

### Example Session

```
aptsheet > agents
  [Shows list of agents]

aptsheet > use 74969f87
  Agent selected: srv-oteria

aptsheet (srv-oteria) > shell whoami
  ✅ Task created: task_abc123
  ⏳ Waiting for execution...
  ✅ Task completed!
  
  ═══════════════════════════════════════
  RESULT
  ═══════════════════════════════════════
  otadmin
  ═══════════════════════════════════════

aptsheet (srv-oteria) > ls /tmp
  [Shows directory listing]

aptsheet (srv-oteria) > back

aptsheet > stats
  [Shows server statistics]
```

## Architecture

### Technology Stack
- **Backend**: Flask + Flask-SocketIO
- **Frontend**: Vanilla JavaScript + Socket.IO client
- **Communication**: WebSockets for real-time updates
- **Database**: SQLite (shared with C2 server)

### Communication Flow

```
Browser (WebSocket) ↔ Flask-SocketIO ↔ CLI Server ↔ Database
                                            ↓
                                      Google Sheets API
```

### Key Components

1. **Web UI Server** (`server/web_ui.py`)
   - Flask app with SocketIO
   - Handles WebSocket connections
   - Routes terminal commands to CLI server

2. **CLI Server** (`server/cli_server.py`)
   - Shared with shell CLI
   - Processes commands
   - Interacts with database

3. **Database** (`c2_state.db`)
   - Caches agent state
   - Stores tasks and results
   - Minimizes API calls

4. **Frontend** (HTML + JS in template)
   - Terminal emulator
   - Real-time updates
   - Multi-tab interface

## Features in Detail

### Real-Time Terminal

The terminal uses WebSockets for **instant** command/response:

1. User types command
2. Command sent via WebSocket
3. Server processes command
4. Result streamed back in real-time
5. Terminal displays formatted output

**No polling, no delays** - everything is push-based.

### Task Monitoring

When you create a task (e.g., `shell whoami`):

1. Task created immediately
2. Terminal shows "Task created: task_abc123"
3. Client automatically polls for result every 3s
4. When task completes, result displays immediately
5. Task removed from active monitor

**You see tasks execute in real-time** - no manual refresh needed.

### Multiple Tabs

The UI has 4 main tabs:

1. **Terminal**: Interactive command interface
2. **Dashboard**: Statistics and metrics
3. **Tasks**: Task history and status
4. **Files**: File browser with download

Switch between them without losing terminal state.

### Sidebar Agent List

The sidebar shows all registered agents:

- **Color-coded status**: Green (active), Orange (registered), Red (offline)
- **Click to select**: One-click agent selection
- **Auto-refresh**: Updates every 10 seconds
- **Agent details**: ID, hostname, OS

## API Endpoints

The web UI also exposes a REST API:

### Agents
```
GET  /api/agents           # List all agents
GET  /api/agent/<id>       # Get agent details
```

### Tasks
```
GET  /api/tasks            # List recent tasks
```

### Files
```
GET  /api/files            # List exfiltrated files
GET  /api/files/<name>     # Download file
```

### Stats
```
GET  /api/stats            # Get server statistics
```

## Security Considerations

### Network Exposure

By default, the web UI binds to `0.0.0.0:5000`, making it **accessible from any network interface**.

**For production:**

1. **Use HTTPS**: Deploy behind nginx with SSL
2. **Restrict access**: Bind to `127.0.0.1` only or use firewall rules
3. **Add authentication**: Implement login system (not included)
4. **Use secure tokens**: Change the `SECRET_KEY` in production

### Development vs Production

**Development (default):**
```bash
python3 server/web_ui.py
```
- Uses Flask development server
- Debug mode disabled
- Good for testing

**Production (recommended):**
```bash
gunicorn -k geventwebsocket.gunicorn.workers.GeventWebSocketWorker \
         -w 1 \
         -b 127.0.0.1:5000 \
         server.web_ui:app
```
- Uses Gunicorn with WebSocket support
- Production-ready
- Better performance

## Troubleshooting

### Web UI won't start

**Error**: `ModuleNotFoundError: No module named 'flask'`

**Solution**:
```bash
pip install flask flask-socketio python-socketio gevent gevent-websocket
```

### WebSocket connection fails

**Error**: Terminal shows "Disconnected from server"

**Possible causes**:
1. Server not running - check `ps aux | grep web_ui`
2. Port blocked - check firewall
3. Wrong URL - verify http://127.0.0.1:5000

**Solution**:
```bash
# Restart server
./start_webui.sh

# Check server logs
tail -f server.log
```

### Terminal not responding

**Error**: Commands don't execute

**Possible causes**:
1. C2 server database not accessible
2. CLI server not initialized
3. Database locked

**Solution**:
```bash
# Check database exists
ls -la c2_state.db

# Restart C2 server (if running standalone)
./run.sh stop-server
./run.sh start-server

# Restart web UI
./start_webui.sh
```

### Tasks not completing

**Error**: Task stuck in "pending" state

**Possible causes**:
1. Agent not polling (agent offline)
2. Sheet not accessible
3. API quota exceeded

**Solution**:
```bash
# Check agent is running
# Check agent sheet has tasks

# Verify task in database
sqlite3 c2_state.db "SELECT * FROM tasks WHERE status='pending';"

# Check server logs
tail -f server.log
```

## Advanced Usage

### Running with Main C2 Server

The web UI can run **independently** OR **alongside** the C2 server:

**Option 1: Standalone (for testing)**
```bash
# Start web UI only
./start_webui.sh
```
- Uses existing database (c2_state.db)
- Read-only access to agents/tasks
- Can create new tasks
- Database must be populated by C2 server

**Option 2: Alongside C2 (production)**
```bash
# Terminal 1: Start C2 server
./run.sh start-server

# Terminal 2: Start web UI
./start_webui.sh
```
- Both share the same database
- C2 server populates data
- Web UI provides interface
- Best for production use

### Customizing the Interface

The web UI is a **single-file template** (`templates/dashboard.html`) that you can customize:

**Colors**:
```css
/* Change theme colors */
--primary-color: #00ff00;   /* Green */
--bg-color: #0a0a0a;        /* Black */
--text-color: #e0e0e0;      /* Light gray */
```

**Terminal Font**:
```css
font-family: 'JetBrains Mono', monospace;
```

**Auto-refresh Interval**:
```javascript
setInterval(() => {
    loadSidebarAgents();
    loadHeaderStats();
}, 10000);  // 10 seconds
```

### Port Configuration

To change the port (default 5000):

**Edit `server/web_ui.py`**:
```python
socketio.run(app, host='0.0.0.0', port=8080, debug=False)
```

Or set via environment variable:
```bash
PORT=8080 python3 server/web_ui.py
```

## Comparison: Web UI vs Shell CLI

| Feature | Shell CLI | Web UI |
|---------|-----------|--------|
| Commands | ✅ All commands | ✅ All commands |
| Real-time updates | ✅ Yes | ✅ Yes (WebSocket) |
| Task monitoring | ✅ Inline | ✅ Dedicated panel |
| Agent list | ✅ Command | ✅ Sidebar |
| File browser | ❌ No | ✅ Yes |
| Dashboard | ❌ No | ✅ Yes |
| Remote access | ❌ SSH only | ✅ Browser |
| Multi-user | ❌ No | ✅ Yes (planned) |
| Mobile friendly | ❌ No | ✅ Yes |

**Both use the exact same backend** - commands behave identically!

## Performance

### Resource Usage
- **Memory**: ~50-100 MB
- **CPU**: <1% idle, <5% active
- **Network**: Minimal (only during commands)

### Scalability
- **Concurrent users**: 10-20 (development server)
- **Agents**: Unlimited (limited by database)
- **WebSocket connections**: Limited by OS (1000+)

**For high-load production**, use Gunicorn with multiple workers.

## Future Enhancements

Planned features:

- [ ] User authentication (login system)
- [ ] Multi-user sessions
- [ ] Command auto-completion
- [ ] Syntax highlighting for code
- [ ] File preview (images, text)
- [ ] Agent health charts
- [ ] Task templates
- [ ] Batch operations
- [ ] Dark/light theme toggle
- [ ] Mobile app

## Summary

The AptSheet Web UI provides a **powerful, modern interface** for C2 operations:

✅ **Full CLI functionality** - Every shell command available  
✅ **Real-time updates** - WebSocket-based instant feedback  
✅ **Beautiful interface** - Modern, clean design  
✅ **Easy to use** - One-click agent selection  
✅ **No API overhead** - Uses shared database  
✅ **Browser-based** - Access from anywhere  
✅ **Mobile-friendly** - Responsive design  

**Quick Start**:
```bash
./start_webui.sh
# Open http://127.0.0.1:5000
```

**Questions?** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) or check server logs.
