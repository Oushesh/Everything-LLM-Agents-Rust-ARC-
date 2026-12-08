
## Problem Statement:
   You have programmed the MCP Server in python using `Fastmcp`, you need to test it with the MCP client using HTTP transport. You activateted: stateless_htpp to true and json_response to true so the server cannot communicate with the client. Try to fix it.  

 
   
## Gamified Exercises: 
   <Have a code here: >
   
## Reference: 
   https://app.datacamp.com/campus/courses/model-context-protocol-advanced-topics/transports-and-communication?ex=11&skip_variants_modal=true

## StreamableHTTP Issues: 
   StreamableHTTP Issues.
   
   Theree are 4 issues with StreamableHTTP Issues: 

   1. Some MCP functionality relies on a server making a request to a client.

   2. With HTTP, it's challenging to allow a server to make a request to a client.

   3. StreamableHTTP has a workaound to fix all of this.

   4. In some scenarios, you'll want to set 'stateless_http' and 'json_response" to True, which breaks the workaround.

      