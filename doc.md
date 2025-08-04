# Google Workspace MCP + ADK Integration Setup

This guide shows how to properly integrate the Google Workspace MCP server with Google ADK following the official documentation.

## Prerequisites

1. **ADK Setup**: Follow the [ADK quickstart guide](https://google.github.io/adk-docs/get-started/quickstart/#venv-install)
2. **Python 3.9+**: Required for MCP
3. **Node.js and npx**: For community MCP servers (if needed)
4. **Google Cloud Project**: With OAuth 2.0 credentials

## Step 1: Setup Google Workspace MCP Server

```bash
# Clone and setup the Google Workspace MCP server
git clone https://github.com/taylorwilsdon/google_workspace_mcp.git
cd google_workspace_mcp

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

## Step 2: Google Cloud Configuration

1. **Create OAuth 2.0 Credentials**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create/select a project
   - Enable APIs: Calendar, Drive, Gmail, Docs
   - Create OAuth 2.0 credentials (Desktop application type)
   - Download as `client_secret.json`

2. **Configure OAuth Redirect URI**:
   ```
   http://localhost:8000/oauth2callback
   ```

3. **Place credentials file**:
   ```bash
   # Put client_secret.json in the google_workspace_mcp root directory
   cp /path/to/downloaded/client_secret.json ./client_secret.json
   
   # Add to .gitignore (IMPORTANT!)
   echo "client_secret.json" >> .gitignore
   ```

## Step 3: Setup ADK Agent

1. **Create agent directory structure**:
   ```bash
   mkdir -p adk_agent_samples/google_workspace_agent
   cd adk_agent_samples/google_workspace_agent
   ```

2. **Create the agent files** (use the artifacts provided above):
   - `agent.py` - Main agent definition
   - `__init__.py` - Package initialization  
   - `async_agent.py` - For use outside adk web

3. **Create environment file**:
   ```bash
   # Create .env in parent directory (adk_agent_samples/)
   cd ..
   touch .env
   ```

4. **Configure environment variables** in `.env`:
   ```bash
   # Required for OAuth in development
   OAUTHLIB_INSECURE_TRANSPORT=1

   # Google Workspace MCP server path (UPDATE THIS!)
   WORKSPACE_MCP_PATH=/absolute/path/to/your/google_workspace_mcp

   # Your Google email for authentication
   GOOGLE_USER_EMAIL=your-email@gmail.com

   # MCP server configuration
   WORKSPACE_MCP_BASE_URI=http://localhost
   WORKSPACE_MCP_PORT=8000
   ```

## Step 4: Update Configuration

**IMPORTANT**: Update the paths in `agent.py`:

```python
# Replace this line in agent.py:
WORKSPACE_MCP_PATH = "/path/to/your/google_workspace_mcp"

# With the actual absolute path:
WORKSPACE_MCP_PATH = "/Users/yourname/projects/google_workspace_mcp"
```

## Step 5: Run with adk web

```bash
# Navigate to the parent directory of your agent
cd adk_agent_samples

# Start ADK web interface
adk web

# If you encounter subprocess transport errors on Windows:
adk web --no-reload
```

## Step 6: Run Standalone (Outside adk web)

```bash
# Interactive mode
python google_workspace_agent/async_agent.py --mode interactive

# Single query
python google_workspace_agent/async_agent.py --query "List my calendars"

# Demo modes
python google_workspace_agent/async_agent.py --mode demo-calendar
python google_workspace_agent/async_agent.py --mode demo-drive
python google_workspace_agent/async_agent.py --mode demo-gmail
```

## Authentication Flow

1. **First Use**: The agent will detect missing credentials and call `start_auth`
2. **Browser OAuth**: A URL will be provided - open it in your browser
3. **Grant Permissions**: Log in and authorize the requested scopes
4. **Automatic Return**: Browser redirects to localhost callback
5. **Token Storage**: Credentials are cached for future use

## Available Tools

The agent exposes these Google Workspace tools:

### Calendar
- `start_auth` - Initialize OAuth authentication
- `list_calendars` - List user's calendars
- `get_events` - Get events from a calendar

### Drive  
- `search_drive_files` - Search files in Drive
- `get_drive_file_content` - Read file content
- `list_drive_items` - List items in a folder
- `create_drive_file` - Create new files

### Gmail
- `search_gmail_messages` - Search email messages  
- `get_gmail_message_content` - Read specific emails

### Docs
- `search_docs` - Search Google Docs
- `get_doc_content` - Read document content
- `list_docs_in_folder` - List docs in a folder
- `create_doc` - Create new documents

## Example Interactions

### In adk web UI:
- "List my calendars"
- "Show me events for today"
- "Search for PDF files in my Drive"
- "Find unread emails"
- "Read the document titled 'Project Plan'"

### First-time authentication:
- "Please authenticate my Google Workspace account"
- Agent will provide OAuth URL and guide through the process

## Troubleshooting

### Common Issues:

1. **Path not found**: Ensure `WORKSPACE_MCP_PATH` is absolute and correct
2. **OAuth errors**: Check `OAUTHLIB_INSECURE_TRANSPORT=1` is set
3. **API not enabled**: Verify Calendar, Drive, Gmail, Docs APIs are enabled
4. **Credentials invalid**: Ensure `client_secret.json` is valid and in correct location

### Debug Steps:

1. **Test MCP server directly**:
   ```bash
   cd google_workspace_mcp
   python main.py
   # Should start server on port 8000
   ```

2. **Check agent logs**: Look for connection and authentication errors
3. **Verify environment**: Ensure all environment variables are set correctly

## Security Notes

- **Never commit** `client_secret.json` to version control
- **Use HTTPS** for production deployments (not localhost)
- **Limit OAuth scopes** to minimum required permissions
- **Secure token storage** in production environments

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   ADK Agent     │    │  MCP Toolset    │    │ Workspace MCP   │
│                 │    │                 │    │     Server      │
│ ┌─────────────┐ │    │ ┌─────────────┐ │    │ ┌─────────────┐ │
│ │   Gemini    │ │◄──►│ │ MCP Client  │ │◄──►│ │ OAuth +     │ │
│ │    Model    │ │    │ │             │ │    │ │ Google APIs │ │
│ └─────────────┘ │    │ └─────────────┘ │    │ └─────────────┘ │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

The integration follows the official ADK pattern where:
1. **ADK Agent** uses **MCPToolset** to connect to the **MCP Server**
2. **MCPToolset** handles MCP protocol communication and tool discovery
3. **MCP Server** manages Google OAuth and API interactions
4. **Tools** are automatically discovered and exposed to the agent