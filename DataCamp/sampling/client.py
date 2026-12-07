import asyncio
from anthropic import AsyncAnthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import stdio_client
from mcp.client.session import RequestContext

from mcp.types import (
    CreateMessageRequestParams,
    CreateMessageResult,
    TextContent,
    SamplingMessage,
)


anthropic_client = AsyncAnthropic ()
model = "claude-sonnet-4-0"

server_params = StdioServerParameters(
    command = "uv",
    args = ["run","server.py"],
    
)

#Code is aync
async def chat ():