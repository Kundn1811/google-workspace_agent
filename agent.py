# ./adk_agent_samples/google_workspace_agent/agent.py
"""
Google Workspace ADK Agent using MCPToolset
Following official ADK documentation for MCP integration
"""

import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

# Path to the Google Workspace MCP server
# IMPORTANT: Replace this with the ABSOLUTE path to your google_workspace_mcp directory
WORKSPACE_MCP_PATH = "/path/to/your/google_workspace_mcp"

if WORKSPACE_MCP_PATH == "/path/to/your/google_workspace_mcp":
    print("WARNING: WORKSPACE_MCP_PATH is not set. Please update it in agent.py.")
    print("Set it to the absolute path of your google_workspace_mcp directory")

# Google email for OAuth authentication
# You can also set this as an environment variable: GOOGLE_USER_EMAIL
USER_EMAIL = os.environ.get("GOOGLE_USER_EMAIL", "your-email@gmail.com")

if USER_EMAIL == "your-email@gmail.com":
    print("WARNING: Please set GOOGLE_USER_EMAIL environment variable or update USER_EMAIL in agent.py")

root_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='google_workspace_assistant',
    instruction='''You are a helpful AI assistant with access to Google Workspace tools.
    
You can help users with:
- Calendar management: List calendars, view events, schedule meetings
- Google Drive: Search files, read documents, create new files
- Gmail: Search emails, read message content  
- Google Docs: Search documents, read content, create new docs

Available tools:
- start_auth: Initialize OAuth authentication for Google Workspace
- list_calendars: List user's available calendars
- get_events: Get events from a specific calendar (use 'primary' for main calendar)
- search_drive_files: Search for files in Google Drive
- get_drive_file_content: Read content from Drive files
- list_drive_items: List items in a Drive folder
- create_drive_file: Create new files in Drive
- search_gmail_messages: Search for Gmail messages
- get_gmail_message_content: Read specific email messages
- search_docs: Search for Google Docs
- get_doc_content: Read content from Google Docs
- list_docs_in_folder: List docs in a specific folder
- create_doc: Create new Google Docs

When working with dates/times, use RFC3339 format (e.g., 2025-05-20T09:00:00Z).
For calendar_id, use 'primary' for the user's main calendar unless they specify otherwise.
Always provide helpful formatting and context when presenting results to users.

If authentication is needed, guide the user through the OAuth flow by calling start_auth first.
''',
    tools=[
        MCPToolset(
            connection_params=StdioServerParameters(
                command='python',
                args=['main.py'],
                # Set the working directory to the MCP server location
                cwd=WORKSPACE_MCP_PATH,
                # Pass required environment variables to the MCP server
                env={
                    "OAUTHLIB_INSECURE_TRANSPORT": "1",  # For local development
                    "WORKSPACE_MCP_BASE_URI": "http://localhost",
                    "WORKSPACE_MCP_PORT": "8000",
                    **os.environ  # Include existing environment variables
                }
            ),
            # Optional: Filter specific tools if you don't want all tools exposed
            # tool_filter=[
            #     'start_auth', 'list_calendars', 'get_events',
            #     'search_drive_files', 'get_drive_file_content',
            #     'search_gmail_messages', 'get_gmail_message_content',
            #     'search_docs', 'get_doc_content'
            # ]
        )
    ],
)