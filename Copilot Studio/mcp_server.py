import sys
from typing import Optional, Dict, Any
from mcp.server.fastmcp import FastMCP
from direct_line import DirectLineClient

# Initialize MCP Server
mcp = FastMCP("caresource-agent")
dl_client = DirectLineClient()

@mcp.tool()
async def invoke_copilot_agent(message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Invoke the CareSource Copilot Studio agent with a user prompt and return its response.

    Args:
        message: The prompt, question, or task to send to the CareSource Copilot Studio agent.
        conversation_id: Optional existing conversation ID. Provide this to continue an ongoing conversation session.

    Returns:
        Dictionary containing:
            - conversation_id: The conversation ID for context continuity in follow-ups.
            - response: The text response from the CareSource agent.
    """
    try:
        session = await dl_client.get_or_create_session(conversation_id)
        await dl_client.send_message(session, message)
        response_text, _ = await dl_client.get_response(session)
        return {
            "conversation_id": session.conversation_id,
            "response": response_text
        }
    except Exception as exc:
        return {
            "conversation_id": conversation_id or "error",
            "error": str(exc),
            "response": f"Error communicating with Copilot Studio agent: {exc}"
        }

if __name__ == "__main__":
    # Runs using stdio transport by default
    mcp.run()
