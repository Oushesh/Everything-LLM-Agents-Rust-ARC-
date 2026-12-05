// Goal: Core library expoing public API to tests
use cedar_policy::{Authorizer,Context,Decision, Entities,PolicySet,Request};
use std::str::FromStr;


// 1. Move your evaluation setup into a reusable function
pub fn evaluate_photo_access(resource_id: &str) -> Result<Decision, Box<dyn std::error::Error>> {
    let policy_src = r#"
        permit (
            principal == User::"alice",
            action == Action::"view",
            resource in Album::"jane_vacation"
        );
    "#;
    let policies = PolicySet::from_str(policy_src)?;

    let entities_json = r#"
    [
        { "uid": {"type":"User","id":"alice"}, "attrs": {"age":18}, "parents": [] },
        { "uid": {"type":"Photo","id":"VacationPhoto94.jpg"}, "attrs":{}, "parents":[{"type":"Album","id":"jane_vacation"}] },
        { "uid": {"type":"Photo","id":"SecretPhoto94.jpg"}, "attrs":{}, "parents":[{"type":"Album","id":"jane_secrets"}] }
    ]
    "#;
    let entities = Entities::from_json_str(entities_json, None)?;
    let authorizer = Authorizer::new();

    let req = Request::new(
        r#"User::"alice""#.parse()?,
        r#"Action::"view""#.parse()?,
        format!(r#"Photo::"{resource_id}""#).parse()?,
        Context::empty(),
        None,
    )?;

    Ok(authorizer.is_authorized(&req, &policies, &entities).decision())
}


