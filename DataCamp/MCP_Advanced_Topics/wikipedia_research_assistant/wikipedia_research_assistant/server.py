from mcp.server.fastmcp import FastMCP
from mcp_server.tools.research import research 


mcp = FastMCP(
    "mcp-server",
    stateless_http=True,
    json_response= True,
)


mcp.add_tool(research)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")



"""
Prepare the course materials where communication server client is 
hard because the server dont know the address of the client.
"""