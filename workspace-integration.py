"""
Google ADK Integration with Google Workspace MCP Server
This example shows how to integrate the Google Workspace MCP server with Google ADK
"""

import asyncio
import json
import httpx
from typing import Dict, List, Any, Optional
from google.adk import Agent, AgentConfig
from google.adk.tools import Tool


class GoogleWorkspaceTools:
    """Google Workspace MCP tools integration for ADK"""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000"):
        self.mcp_server_url = mcp_server_url
        self.session_id = None
        
    async def _make_mcp_request(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make a request to the MCP server"""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.mcp_server_url}/mcp",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()
    
    async def initialize_auth(self, user_email: str) -> str:
        """Initialize OAuth authentication for Google Workspace"""
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {
                    "name": "start_auth",
                    "arguments": {"user_google_email": user_email}
                }
            )
            return result.get("result", {}).get("content", [{}])[0].get("text", "")
        except Exception as e:
            return f"Authentication initialization failed: {str(e)}"

    # Calendar Tools
    async def list_calendars(self) -> List[Dict[str, Any]]:
        """List user's Google Calendars"""
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {"name": "list_calendars", "arguments": {}}
            )
            return result.get("result", {}).get("content", [])
        except Exception as e:
            return [{"error": f"Failed to list calendars: {str(e)}"}]
    
    async def get_calendar_events(self, calendar_id: str = "primary", 
                                time_min: Optional[str] = None,
                                time_max: Optional[str] = None,
                                max_results: int = 10) -> List[Dict[str, Any]]:
        """Get events from a calendar"""
        params = {
            "calendar_id": calendar_id,
            "max_results": max_results
        }
        if time_min:
            params["time_min"] = time_min
        if time_max:
            params["time_max"] = time_max
            
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {"name": "get_events", "arguments": params}
            )
            return result.get("result", {}).get("content", [])
        except Exception as e:
            return [{"error": f"Failed to get events: {str(e)}"}]

    # Drive Tools
    async def search_drive_files(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search files in Google Drive"""
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {
                    "name": "search_drive_files",
                    "arguments": {"query": query, "max_results": max_results}
                }
            )
            return result.get("result", {}).get("content", [])
        except Exception as e:
            return [{"error": f"Failed to search Drive files: {str(e)}"}]
    
    async def get_drive_file_content(self, file_id: str, mime_type: Optional[str] = None) -> Dict[str, Any]:
        """Get content of a Drive file"""
        params = {"file_id": file_id}
        if mime_type:
            params["mime_type"] = mime_type
            
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {"name": "get_drive_file_content", "arguments": params}
            )
            return result.get("result", {})
        except Exception as e:
            return {"error": f"Failed to get file content: {str(e)}"}

    # Gmail Tools
    async def search_gmail_messages(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search Gmail messages"""
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {
                    "name": "search_gmail_messages",
                    "arguments": {"query": query, "max_results": max_results}
                }
            )
            return result.get("result", {}).get("content", [])
        except Exception as e:
            return [{"error": f"Failed to search Gmail: {str(e)}"}]

    # Docs Tools
    async def search_docs(self, query: str, page_size: int = 10) -> List[Dict[str, Any]]:
        """Search Google Docs"""
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {
                    "name": "search_docs",
                    "arguments": {"query": query, "page_size": page_size}
                }
            )
            return result.get("result", {}).get("content", [])
        except Exception as e:
            return [{"error": f"Failed to search Docs: {str(e)}"}]
    
    async def get_doc_content(self, document_id: str) -> Dict[str, Any]:
        """Get content of a Google Doc"""
        try:
            result = await self._make_mcp_request(
                "tools/call",
                {"name": "get_doc_content", "arguments": {"document_id": document_id}}
            )
            return result.get("result", {})
        except Exception as e:
            return {"error": f"Failed to get doc content: {str(e)}"}


class WorkspaceAgent(Agent):
    """ADK Agent with Google Workspace capabilities"""
    
    def __init__(self, config: AgentConfig, user_email: str):
        super().__init__(config)
        self.workspace_tools = GoogleWorkspaceTools()
        self.user_email = user_email
        self._setup_tools()
    
    def _setup_tools(self):
        """Setup Google Workspace tools for the agent"""
        
        @Tool(name="list_calendars", description="List user's Google Calendars")
        async def list_calendars_tool() -> str:
            calendars = await self.workspace_tools.list_calendars()
            return json.dumps(calendars, indent=2)
        
        @Tool(name="get_calendar_events", description="Get events from a calendar")
        async def get_events_tool(calendar_id: str = "primary", 
                                time_min: str = None, 
                                time_max: str = None) -> str:
            events = await self.workspace_tools.get_calendar_events(
                calendar_id, time_min, time_max
            )
            return json.dumps(events, indent=2)
        
        @Tool(name="search_drive", description="Search files in Google Drive")
        async def search_drive_tool(query: str, max_results: int = 10) -> str:
            files = await self.workspace_tools.search_drive_files(query, max_results)
            return json.dumps(files, indent=2)
        
        @Tool(name="search_gmail", description="Search Gmail messages")
        async def search_gmail_tool(query: str, max_results: int = 10) -> str:
            messages = await self.workspace_tools.search_gmail_messages(query, max_results)
            return json.dumps(messages, indent=2)
        
        @Tool(name="search_docs", description="Search Google Docs")
        async def search_docs_tool(query: str, page_size: int = 10) -> str:
            docs = await self.workspace_tools.search_docs(query, page_size)
            return json.dumps(docs, indent=2)
        
        # Register tools with the agent
        self.add_tool(list_calendars_tool)
        self.add_tool(get_events_tool)
        self.add_tool(search_drive_tool)
        self.add_tool(search_gmail_tool)
        self.add_tool(search_docs_tool)
    
    async def initialize_workspace_auth(self) -> str:
        """Initialize Google Workspace authentication"""
        return await self.workspace_tools.initialize_auth(self.user_email)


# Example usage
async def create_workspace_agent():
    """Create and configure a Workspace-enabled ADK agent"""
    
    config = AgentConfig(
        name="WorkspaceAssistant",
        description="AI assistant with Google Workspace integration",
        model="gemini-1.5-pro",  # or your preferred model
        instructions="""
        You are a helpful AI assistant with access to Google Workspace tools.
        You can help users with:
        - Managing their calendar and events
        - Searching and reading files in Google Drive
        - Finding and reading emails in Gmail
        - Searching and reading Google Docs
        
        Always ask for clarification if you need more specific information
        to help the user effectively.
        """
    )
    
    # Create agent with workspace capabilities
    agent = WorkspaceAgent(config, user_email="user@example.com")
    
    # Initialize authentication (user will need to complete OAuth flow)
    auth_url = await agent.initialize_workspace_auth()
    if "http" in auth_url:
        print(f"Please complete authentication at: {auth_url}")
    
    return agent


# Setup and deployment example
async def main():
    """Main function to demonstrate the integration"""
    
    # Create the workspace agent
    agent = await create_workspace_agent()
    
    # Example: Start the agent's development UI
    # This would typically be handled by ADK's built-in mechanisms
    print("Workspace Agent created successfully!")
    print("Available tools:")
    for tool_name in ["list_calendars", "get_calendar_events", "search_drive", 
                     "search_gmail", "search_docs"]:
        print(f"  - {tool_name}")


if __name__ == "__main__":
    asyncio.run(main())