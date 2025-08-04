# ./adk_agent_samples/google_workspace_agent/async_agent.py
"""
Google Workspace ADK Agent for use outside of adk web
Demonstrates proper async initialization and cleanup of MCP connections
"""

import os
import asyncio
from dotenv import load_dotenv
from google.genai import types
from google.adk.agents.llm_agent import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

# Load environment variables
load_dotenv('../.env')

# Configuration
WORKSPACE_MCP_PATH = os.environ.get("WORKSPACE_MCP_PATH", "/path/to/your/google_workspace_mcp")
USER_EMAIL = os.environ.get("GOOGLE_USER_EMAIL", "your-email@gmail.com")

async def get_workspace_agent_async():
    """Creates an ADK Agent with Google Workspace MCP tools."""
    
    # Validate configuration
    if WORKSPACE_MCP_PATH == "/path/to/your/google_workspace_mcp":
        raise ValueError("Please set WORKSPACE_MCP_PATH environment variable")
    
    if USER_EMAIL == "your-email@gmail.com":
        print("WARNING: Please set GOOGLE_USER_EMAIL environment variable")
    
    # Create MCPToolset for Google Workspace
    workspace_toolset = MCPToolset(
        connection_params=StdioServerParameters(
            command='python',
            args=['main.py'],
            cwd=WORKSPACE_MCP_PATH,
            env={
                "OAUTHLIB_INSECURE_TRANSPORT": "1",
                "WORKSPACE_MCP_BASE_URI": "http://localhost", 
                "WORKSPACE_MCP_PORT": "8000",
                "GOOGLE_USER_EMAIL": USER_EMAIL,
                **os.environ
            }
        ),
        # Optional: Filter to specific tools
        tool_filter=[
            'start_auth',
            'list_calendars', 
            'get_events',
            'search_drive_files',
            'get_drive_file_content', 
            'list_drive_items',
            'create_drive_file',
            'search_gmail_messages',
            'get_gmail_message_content',
            'search_docs',
            'get_doc_content',
            'list_docs_in_folder',
            'create_doc'
        ]
    )
    
    # Create the ADK agent
    workspace_agent = LlmAgent(
        model='gemini-2.0-flash',
        name='workspace_assistant',
        instruction='''You are a Google Workspace AI assistant with access to Calendar, Drive, Gmail, and Docs.

Key capabilities:
- Calendar: List calendars, view/manage events
- Drive: Search, read, and create files  
- Gmail: Search and read emails
- Docs: Search, read, and create documents

Important notes:
- For first-time use, call start_auth to initiate OAuth authentication
- Use 'primary' for the main calendar unless specified otherwise
- Use RFC3339 format for dates (e.g., 2025-05-20T09:00:00Z)
- Always provide clear, formatted responses

Authentication flow:
1. If user needs to access Workspace data for the first time, call start_auth
2. Guide user through the OAuth browser flow  
3. Once authenticated, all other tools will work seamlessly

Be helpful, clear, and proactive in assisting with Workspace tasks.
''',
        tools=[workspace_toolset]
    )
    
    return workspace_agent, workspace_toolset

async def run_workspace_query(query: str):
    """Run a single query against the Workspace agent."""
    
    # Initialize services
    session_service = InMemorySessionService()
    artifacts_service = InMemoryArtifactService()
    
    # Create session
    session = await session_service.create_session(
        state={}, 
        app_name='workspace_assistant_app',
        user_id='workspace_user'
    )
    
    print(f"User Query: '{query}'")
    
    # Create agent and toolset
    workspace_agent, workspace_toolset = await get_workspace_agent_async()
    
    try:
        # Create runner
        runner = Runner(
            app_name='workspace_assistant_app',
            agent=workspace_agent,
            artifact_service=artifacts_service,
            session_service=session_service,
        )
        
        # Prepare user message
        content = types.Content(
            role='user', 
            parts=[types.Part(text=query)]
        )
        
        print("Running Google Workspace agent...")
        
        # Execute query
        events_async = runner.run_async(
            session_id=session.id,
            user_id=session.user_id, 
            new_message=content
        )
        
        # Process events
        async for event in events_async:
            print(f"Event: {event}")
            
    finally:
        # Cleanup MCP connection
        print("Closing MCP server connection...")
        await workspace_toolset.close()
        print("Cleanup complete.")

async def interactive_mode():
    """Run the agent in interactive mode."""
    
    print("🚀 Google Workspace Assistant")
    print("=" * 50)
    print("Available commands:")
    print("- Ask about your calendar, emails, documents, or files")
    print("- Type 'auth' to initialize Google Workspace authentication")
    print("- Type 'quit' to exit")
    print()
    
    # Initialize services once
    session_service = InMemorySessionService()
    artifacts_service = InMemoryArtifactService()
    
    session = await session_service.create_session(
        state={},
        app_name='workspace_assistant_app', 
        user_id='workspace_user'
    )
    
    # Create agent and toolset once
    workspace_agent, workspace_toolset = await get_workspace_agent_async()
    
    runner = Runner(
        app_name='workspace_assistant_app',
        agent=workspace_agent,
        artifact_service=artifacts_service,
        session_service=session_service,
    )
    
    try:
        while True:
            try:
                # Get user input
                user_input = input("\n💬 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                    
                if not user_input:
                    continue
                
                # Handle auth shortcut
                if user_input.lower() == 'auth':
                    user_input = f"Please start the authentication process for Google Workspace using the email {USER_EMAIL}"
                
                # Create message
                content = types.Content(
                    role='user',
                    parts=[types.Part(text=user_input)]
                )
                
                print("\n🤖 Assistant:")
                
                # Run query
                events_async = runner.run_async(
                    session_id=session.id,
                    user_id=session.user_id,
                    new_message=content
                )
                
                async for event in events_async:
                    # Print assistant responses
                    if hasattr(event, 'response_parts'):
                        for part in event.response_parts:
                            if hasattr(part, 'text'):
                                print(part.text)
                    elif hasattr(event, 'content'):
                        print(event.content)
                        
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                
    finally:
        print("\nClosing Google Workspace connection...")
        await workspace_toolset.close()
        print("👋 Goodbye!")

# Example usage functions
async def demo_calendar():
    """Demo calendar functionality."""
    queries = [
        f"Initialize authentication for {USER_EMAIL}",
        "List my calendars", 
        "Show me my events for today",
        "What meetings do I have this week?"
    ]
    
    for query in queries:
        print(f"\n{'='*60}")
        await run_workspace_query(query)
        print("Waiting 2 seconds before next query...")
        await asyncio.sleep(2)

async def demo_drive():
    """Demo Drive functionality."""
    queries = [
        "Search for PDF files in my Drive",
        "List files in my root Drive folder", 
        "Search for documents containing 'report'"
    ]
    
    for query in queries:
        print(f"\n{'='*60}")
        await run_workspace_query(query)
        await asyncio.sleep(2)

async def demo_gmail():
    """Demo Gmail functionality."""
    queries = [
        "Search for emails from the last week",
        "Find unread emails in my inbox",
        "Search for emails with subject containing 'meeting'"
    ]
    
    for query in queries:
        print(f"\n{'='*60}")
        await run_workspace_query(query)
        await asyncio.sleep(2)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Google Workspace ADK Agent")
    parser.add_argument('--mode', choices=['interactive', 'demo-calendar', 'demo-drive', 'demo-gmail'], 
                       default='interactive', help='Run mode')
    parser.add_argument('--query', help='Single query to run')
    
    args = parser.parse_args()
    
    try:
        if args.query:
            asyncio.run(run_workspace_query(args.query))
        elif args.mode == 'interactive':
            asyncio.run(interactive_mode())
        elif args.mode == 'demo-calendar':
            asyncio.run(demo_calendar())
        elif args.mode == 'demo-drive':
            asyncio.run(demo_drive())
        elif args.mode == 'demo-gmail':
            asyncio.run(demo_gmail())
            
    except KeyboardInterrupt:
        print("\n👋 Exiting...")
    except Exception as e:
        print(f"❌ Error: {e}")