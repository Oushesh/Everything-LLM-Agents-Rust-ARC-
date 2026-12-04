mod db;
mod host;
mod server;


use clap::{Parser,Subcommand};
use db::{create_token, open_db,revoke_token,TokenScope};
use host::{run_agent,McpServerEndpoint};





#[tokio::main]
async fn main() {
    /*
    Call all the other functions here 
    */
    println!("Hello, world!");
}
