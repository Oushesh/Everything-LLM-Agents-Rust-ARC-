## Readme Rust.md
   To connect an LLM to multiple tiny MCP servers, you build an MCP Host (Agent Loop) - the orhcestrator that aggregates tools from all 5 servers, feeds their schemas to the LLM, and routes the LLM's tool calls to the right server using each server's scoped Bearer token.


   Key Question: How do we make sure that the LLM does not mix the 2 things? 

   Well we have one agent that passes the bearer tokens and make decision and the other one that runs with clear premises defined in an .md file.



## Components:
   MCP Host (AgentLoop) -> Communicates with other LLM Agents via POST -> The MCP contains the tool descriptions it can use  

## Scripts needed: 
   src/
   main.rs   # Unified CLI: `serve`, `token`, and `agent`
   db.rs.    # SQLITE persistence, SHA-256 token hashing scope rules 
   host.rs.  # Axum POST /mcp
   server.rs

## Key Concept and How: 
   2 different Tokens are minted with run permissions and the second one with read-only permissions.


   Create Two Scoped Tokens (one with run permissions) one with read-only permissions

   This is the key to managing risk in that MCP server

   Example

   ```
   export GROKBOT_TOKEN=$(./target/release/machinist-mcp token create grokbot --scope run)
   export WATCHER_TOKEN=$(./target/release/machinist-mcp token create watcher --scope read)

   echo "Grokbot: $GROKBOT_TOKEN"
   echo "Watcher: $WATCHER_TOKEN"
   ```

## References to learn Rust: 
   * https://corrode.dev/workshops/
   * https://www.fledgio.com/training
   * https://www.fledgio.com/training/rust-data-pro
   * https://corrode.dev/workshops/