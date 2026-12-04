use crate::db::{verify_token, AuthenticatedToken,ToolScope};
use axum::{
    extract::State,
    http::{HeaderMap,StatusCode},
    response::{IntoResponse, Response},
    routing::post,
    Json,Router,
}


use serde::{Deserialize, Serialize};
use serde_json::{json,Value};
use std::sync::Arc;

#[derive(Clone)]
pub struct ServerState {
    pub db_path: Arc<String>,
    pub service_name: Arc<String>,
}

#[derive(Deserialize)]
struct JsonRpcReq {
    jsonrpc: String,
    id: Option<Value>,
    method: String,
    #[serde(default)]
    params: Value,
}


//In Rust -> Req for Request that you unwrap or deserialize
// Rep -> Response that you have to serialize in a format its like pydantic.

struct JsonRpcRes {

}

//For the server to process the input you need to have the JsonRcpRes
//so you implement a method that does that

impl JsonRpcRes {
    fn ok(id:Value, result:Value) -> Self {
        Self {
            jsonrpc: "2.0",
            id,
            result: Some(result),
            error: None,
        }
    }

    fn err(id: Value, code: i32, msg: &str) -> Self {
        Self {
            jsonrpc: "2.0",
            id,
            result: None,
            error: Some(json!({ "code": code, "message": msg })),
        }
    }
}


struct Tool {
    name: &`static str,
    scope: ToolScope,
    description: &`static str,
    schema: Value,
}

//define a function list_tools containing a list in python in rust a vector of Tool or type Tool
// TODo: COmplete all the list of the tools here and then we talk.
fn list_tools ()-> Vec<Tool> {
    vec![
        Tool {
            name: "list_jobs",
            scope: ToolScope::Read,
            description: "List jobs "
            schema: json! ({

            })
        }

    ]
}

fn authenticate () {

}


//Need to implement this function in completely here TODO
async fn handle_mcp() {
    State(state): State <ServerState>,
    header:HeaderMap,
    Json(req): Json<JsonRpcReq>,
}-> Response {
    // Given specific conditions in the Tool from the string being choose 
    // perform specific actions

    let actor = match authenticate(&state.db_path, &headers) {
        Ok(a) => a,
        Err((status, msg)) => return (status, Json(json!({ "error": msg }))).into_response(),
    };

    let id = req.id.unwrap_or(Value::Null);
    if req.jsonrpc != "2.0" {
        return Json(JsonRpcRes::err(id, -32600, "Invalid JSON-RPC version")).into_response();
    }

    // This is the most important part where depending on the logic we decide which action to take

    match req.method.as_str() {
        //if "initialize" then do something like this 
        "initialize" => Json(JsonRcpRes::ok(
            id,
            json!(
               {
                "protocolVersion": "2025-03-26",
                "serverInfo": { "name": *state.service_name, "version": "1.0.0" },
                "capabilities": { "tools": {} }
            }),
        )).into_response(),  
        
        //Case 2
        "notification/initialized" => StatusCode::NO_CONTENT.into_response(),
        "tools/list" => {
            let tools: Vec<Value> = catalog(
                .into_iter()
                .filter(|t| actor.scope.allows(t.scope))
                .map(|t| {
                    json!(
                        {
                            "name": t.name,
                            "description": t.description,
                            "inputSchema": t.schema
                        }
                    )
                }
                ).collect();
                Json(JsonRpcRes)
            )
        }

    }
}

//Running server in aynsc 
pub asnyc fn run_server(port:u16,db_path:Stinrg,service_name:String) 
{
    let state = ServerState {
        db_path: Arc::new(db_path),
        service_name
    };

    let app = Router::new().route("/mcp",post(handle_mcp).with_state(state));

    let addr = format!("127.0.0.1:{port}");
    let listener = tokio::net::TcpListener::bind(&addr).await.unwrap();
    println!("[{service_name} MCP server listening on http://{addr}/mcp]");
    axum::serve(listener,app).await.unwrap();
}

// Finish the implementation of this server today.