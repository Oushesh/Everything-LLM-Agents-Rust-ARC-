## StreamableHTTP in depth

## Caveats: 
   Over plain HTTP a server can't normally call a client out of the blue. Yet 

## Key Takeaways: 
   StreamableHTTP is more complex that other MCP transports because it has to work around HTTP's limitations.

   The solution is use the SSE workaround. (Server-Sent-Events) So the client opens a request and the server streams messages to the client over that request. (It is not as good as WebSockets). 

   Primary SSE Connection: Used for server-initiated requests and stays open indefinitely.

    (Client opens this up via a GET)

    Tool-Specific SSE Connection: Created for each tool call and clsoes automatically when tool result is sucessfully delivered.

## Message Routing: 

## Configuration Flags breaking workaround: 
   
   
