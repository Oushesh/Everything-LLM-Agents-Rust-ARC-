from fastmcp import FastMCP

## Initialise the server
mcp = FastMCP("Supplement")

#Next you register tools and the tools will be called based
# on the prompt that is given 

SUPPLEMENTS = ["Astaxhin", "Ashwagandha","Fish Oil", "Vit D3", "Magnesium Glycinate", "Omega 3"]

@mcp.tool()
def search_supplements(query:str)->list[str]:
    """
    Find Supplements by title
    """
    q = query.lower().strip()
    return [b for b in SUPPLEMENTS if q in b.lower()]


if __name__ == "__main__":
    mcp.run() # stdio (default) or mcp.run (transport="http",port=8000)

