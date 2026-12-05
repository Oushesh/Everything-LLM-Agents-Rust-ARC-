use cedar_policy::{Authorizer, Context, Decision, Entities, PolicySet, Request};
use std::str::FromStr;
use cedar_mcp::evaluate_photo_access; // This allows us to call evaluate photo access from the lib.rs


fn main() -> Result<(), Box<dyn std::error::Error>> {
    let decision = evaluate_photo_access("VacationPhoto94.jpg")?;
    println!("VacationPhoto94.jpg -> {:?}", decision);
    Ok(())
}


