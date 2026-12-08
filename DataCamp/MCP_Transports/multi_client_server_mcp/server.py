import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from mcp.server.mcpserver import Context, MCPServer
from pydantic import BaseModel


def create_mcp_instance(name: str, mode_label: str) -> MCPServer:
    """
    Create an MCP v2 server instance.
    Transport flags (stateless_http, json_response) are passed to streamable_http_app().
    """
    server = MCPServer(name)

    @server.tool()
    async def add(a: int, b: int, client_name: str, ctx: Context) -> dict:
        """Add two integers and return a structured result."""
        await ctx.info(f"[{client_name}] Computing {a} + {b}...")
        await asyncio.sleep(0.4)
        return {
            "client": client_name,
            "result": a + b,
            "mode": mode_label,
        }

    return server


# Create MCP instances at module level
default_mcp = create_mcp_instance("mcp-default", "stateless-json")
stateless_mcp = create_mcp_instance("mcp-stateless", "stateless-json")
stateful_mcp = create_mcp_instance("mcp-stateful", "stateful-sse")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Start and stop all MCP Streamable HTTP session managers cleanly.
    """
    print("Starting MCP session managers...")
    async with AsyncExitStack() as stack:
        await stack.enter_async_context(default_mcp.session_manager.run())
        await stack.enter_async_context(stateless_mcp.session_manager.run())
        await stack.enter_async_context(stateful_mcp.session_manager.run())
        yield
    print("Stopping MCP session managers...")


class ServerStatus(BaseModel):
    status: str
    endpoints: dict[str, str]


app = FastAPI(
    title="Multi-Client Single-Server MCP Visualizer",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Mcp-Session-Id"],
)


# 1. Serve your interactive visualizer UI
@app.get("/", include_in_schema=False)
async def homepage():
    return FileResponse(Path(__file__).parent / "index.html")


# 2. Health endpoint
@app.get("/api/health", response_model=ServerStatus)
async def health() -> ServerStatus:
    return ServerStatus(
        status="ok",
        endpoints={
            "default": "http://127.0.0.1:8000/mcp",
            "stateless": "http://127.0.0.1:8000/stateless/mcp",
            "stateful": "http://127.0.0.1:8000/stateful/mcp",
        },
    )


# 3. Mount MCP v2 Streamable HTTP sub-applications with transport flags
app.mount(
    "/stateless",
    stateless_mcp.streamable_http_app(stateless_http=False, json_response=True),
)
app.mount(
    "/stateful",
    stateful_mcp.streamable_http_app(stateless_http=False, json_response=False),
)
app.mount(
    "/",
    default_mcp.streamable_http_app(stateless_http=True, json_response=True),
)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
    )