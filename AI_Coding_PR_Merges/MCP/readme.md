## MCP (Model Context Protocol)

## How is the MCP built? 
   WHere the LLM Actually Lives? 
   The LLM lives on the host APP.


## Why is the MCP Architecture so Powerful in Production

   1. Zero Coupling to Any Model: The MCP has no LLM inside. Only the host LLM get to see the description of the MPC which tools can it use and how it calls the tools via POST on the MCP.

   Because your MCP server has no LLM inside it, the exact same 3 scripts work seamlessly with CLAUDE, GPT, Gemini or a local Qwen/Llama model running on vLLM - without changing a single line of server code.

   2. Deterministic Security Boundary: The LLM never touches your database or API keys directly. Even if an agent hallucinates or gets prompt-injected, your db.py or server.py layer deterministically enforces TokenScope.READ vs TokenScope.RUN before executing anything.

   3. Composable: You can stand up 5 tiny MCP servers like this (one for CI/CD) jobs one for SQLITE/Postgres Queries, one for jira) and plug all 5 urls into any agent client.

   4. 

 