use cedar_policy::{Authorizer, Context, Decision, Entities, PolicySet, Request};
use std::str::FromStr;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    // 1. Define the policy (equivalent to policy.cedar)
    let policy_src = r#"
        permit (
            principal == User::"alice",
            action == Action::"view",
            resource in Album::"jane_vacation"
        );
    "#;
    let policies = PolicySet::from_str(policy_src)?;

    // 2. Define the entities graph (entities.json)
    let entities_json = r#"
    [
        {
            "uid": {"type":"User","id":"alice"},
            "attrs": {"age":18},
            "parents": []
        },
        {
            "uid": {"type":"Photo","id":"VacationPhoto94.jpg"},
            "attrs":{},
            "parents":[{"type":"Album","id":"jane_vacation"}]
        },
        {
            "uid": {"type":"Photo","id":"SecretPhoto94.jpg"},
            "attrs":{},
            "parents":[{"type":"Album","id":"jane_secrets"}]
        }
    ]
    "#;
    println!("Hello, world!");

    // Pass 'None' as the second argument for schemaless evaluation
    let entities = Entities::from_json_str(entities_json, None)?;
    let authorizer = Authorizer::new(); // this is a constructor you construct the object authorizer

    // 3. Test 1: Test with the photo of VacationPhoto94.jpg
    let req_allow = Request::new(
        r#"User::"alice""#.parse()?,
        r#"Action::"view""#.parse()?,
        r#"Photo::"VacationPhoto94.jpg""#.parse()?,
        Context::empty(),
        None,
    )?;
    let res_allow = authorizer.is_authorized(&req_allow, &policies, &entities);

    println!("VacationPhoto94.jpg -> {:?}", res_allow.decision());
    assert_eq!(res_allow.decision(), Decision::Allow);

    // 4. Test 2:
    let req_deny = Request::new(
        r#"User::"alice""#.parse()?,
        r#"Action::"view""#.parse()?,
        r#"Photo::"SecretPhoto94.jpg""#.parse()?,
        Context::empty(),
        None,
    )?;

    let res_deny = authorizer.is_authorized(&req_deny, &policies, &entities);
    println!("SecretPhoto94.jpg -> {:?}", res_deny.decision());
    assert_eq!(res_deny.decision(), Decision::Deny);
    Ok(())
}