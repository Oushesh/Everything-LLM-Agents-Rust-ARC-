use rand::{distributions::Alphanumeric,Rng};
use rusqlite::{params,Connection,OptionalExtension};
use sha2::{Digest,Sha256};


//we need to implement the different permissions and scope

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TokenScope{
    Read,
    Run,
    Operator,
    Runner,
}


// implement the the methods 

impl TokenScope {
    pub fn from_str (s: &str) -> Option <Self> 
    {
        match s {
            "READ" => Some (TokenScope::Read),
            "RUN" => Some (TokenScope::Run),
            "OPERATOR" => Some (TokenScope::Operator),
            "RUNNER" => Some (TokenScope::Runner),
            _ => None,
        }   
    }

    pub fn to_str (&self) -> &'static str {
        match self {
            TokenScope::Read => "READ",
            TokenScope::Run => "RUN",
            TokenScope::Operator => "OPERATOR",
            TokenScope::Runner => "RUNNER",
        }
    }

    pub can_host_use_mcp(self) -> bool {
        mathes!(self,Self::Read | Self::Operator | Self::Run )
    }

    pub fn allows(self, required: ToolScope) -> bool {
        match (self, required) {
            (Self::Operator, _) => true,
            (Self::Run, ToolScope::Read | ToolScope::Run) => true,
            (Self::Read, ToolScope::Read) => true,
            _ => false,
        }
    }

}

//why do we need backward mapping here? 

// Why do we need ToolScope -> Read and Run 


pub enum ToolScope {
    Read,
    Run,
}


//This one just opens a new connection in the database
// and 
pub fn open_db(path:&str) -> rusqlite::Result<Connection>{
    let conn = Connection::open(path)?;
    conn.execute_batch (
        //Here we write all the different sql and stuffs here
       "CREATE TABLE IF NOT EXISTS api_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            token_hash TEXT NOT NULL UNIQUE,
            scope TEXT NOT NULL CHECK(scope IN ('read', 'run', 'operator', 'runner')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            revoked_at TEXT
        );",

    )?;
    Ok(conn)
}


pub fn hash_token(raw: &str) -> String {
    let mut hasher = Sha256::new();
    hasher.update(raw.as_bytes());
    hex::encode(hasher.finalize())
}

pub fn create_token(db_path: &str, name: &str, scope: TokenScope) -> rusqlite::Result<String> {
    let conn = open_db(db_path)?;
    let secret: String = rand::thread_rng()
        .sample_iter(&Alphanumeric)
        .take(32)
        .map(char::from)
        .collect();
    let raw = format!("mch_{secret}");
    let hashed = hash_token(&raw);

    conn.execute(
        "DELETE FROM api_tokens WHERE name = ?1 AND revoked_at IS NOT NULL",
        params![name],
    )?;
    conn.execute(
        "INSERT INTO api_tokens (name, token_hash, scope) VALUES (?1, ?2, ?3)",
        params![name, hashed, scope.as_str()],
    )?;
    Ok(raw)
}

pub fn verify_token(db_path: &str, raw: &str) -> Result<AuthenticatedToken, (u16, &'static str)> {
    let conn = open_db(db_path).map_err(|_| (500, "Database error"))?;
    let hashed = hash_token(raw);

    let row: Option<(String, String, Option<String>)> = conn
        .query_row(
            "SELECT name, scope, revoked_at FROM api_tokens WHERE token_hash = ?1",
            params![hashed],
            |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)),
        )
        .optional()
        .map_err(|_| (500, "Database query error"))?;

    let Some((name, scope_str, revoked_at)) = row else {
        return Err((401, "Invalid bearer token"));
    };
    if revoked_at.is_some() {
        return Err((401, "Token has been revoked"));
    }

    let scope = TokenScope::from_str(&scope_str).ok_or((500, "Corrupt token scope"))?;
    if !scope.can_use_mcp() {
        return Err((403, "Runner tokens cannot access MCP"));
    }

    Ok(AuthenticatedToken { name, scope })
}

// Need to complete this and start the company here.