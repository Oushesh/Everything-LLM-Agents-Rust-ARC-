import asyncio 
from contextlib import AsyncExitStack, asynccontextmanager 
from pathlib import Path 

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from mcp.server.fastmcp import Context, FastMCP 



def create_mcp_instance(name:str,stateless:bool,json_resp:bool) -> FastMCP:
    """
    name: string of FastMCP
    stateless: True or False
    json_resp: True or False 

    We also call the add function - function tool call
    and return the updated server.

    """
    server = FastMCP(
        name,
        stateless_http=stateless,
        json_response=json_resp
    )

    @server.tool()
    async def add(a:int,b:int,client_name:str,ctx:Context)->dict:
        """
        Context: comes from Samplign from client to server and outsource of the work without seeing the credentials in the first place
        I return my result as json resposne in fastmcp, fastapi style
        """
        await ctx.info()
        await asyncio.sleep(0.4)
        return {
            "client":client_name,
            "result":a+b,
            "mode": "stateless-json" if stateless else "stateful-json"
        }
    return server




@asynccontextmanager
async def lifespan(app:FastAPI):
    """
    Lifespan: used for start and stop of the application
    """
    print("Starting...")
    yield
    print("Stopping...")

    async with AsyncExitStack() as stack:
        await stack.enter_async_context

class ServerStatus(BaseModel):
    status:str
    endpoints: dict[str,str]

if __name__ == "__main__":
    server_name = "test"
    stateless= True
    json_resp= True
    

    # We wanna have 2 types of servers which we toggle between stateless and stateful
    stateless_mcp = create_mcp_instance("mcp-staless",True,True)
    stateful_mcp = create_mcp_instance("mcp-stateful",False,False)


    # Call the FastApI

    app = FastAPI(
        title="Multi-Client Single-Server MCP Visualizer",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"], #allow_methods= ["GET","POST","DELETE","OPTIONS"],
        allow_headers=["*"],
    )

    #1. Server your interactive visualizer UI
    @app.get("/",include_in_schema=False)
    async def homepage():
        return FileResponse(Path(__file__).parent/"index.html") #this serves the static file you have 

    #2. Add health endpoint

    @app.get("/api/health",response_model=ServerStatus)
    
    #3. Add tests for frontend



    


