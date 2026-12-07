## Model Context Protocol: Advanced Topics

## Transport Protocol
   MCP - Model Context Protocol uses 2 ways to transport message between client and server.

   Usually for initialisation you use: Standard IO transport but for larger files you use HTTP transport.
   

## Standard IO Transport
   Client -> launch a server -> 
   ![IO_Transport](.png)
   ![IO_Transport_001](.png)

   Usually its a three way handshake, client call server and server gives info back and confirmation or so.

## Example Code with Tool Calling: Add Function

   ```python

   @mcp.tool()
   def add(a:int,b:int,ctx:Context)-> int:
        await ctx.info("Waiting to process the addition of the 2 numbers:")
        await asyncio.sleep(2)
        result = a + b
        await ctx.info(f"The result is: {result}")
        return result

   if __name__ == "__main__":
        mcp.run(transport="stdio")
   ```

## Exercise of the STDIO Transport: 
   
## The STDIO Transport: 
   Why this matters: 
   Understanding stdio transport is crucial because it represents the "ideal" case where bidirectional communication is seamless. 

   Other transposrts like HTTP, have limitations. which ones? 
   Example: server cannot always initiate side requests. why? 


## Exercise: 
   Initialise an MCP connection in the right order: 
   
   client talks to server using the sampling technique.

   The client sends an initialize request with its capabilities. 

   The server responds with an "initialize" result listing its capabilities. 

   The client sends an "initialized" notification (and expects no reply)

   The client sends a "tools/call" request to invoke a tool.


   