use cedar_policy::{Authorizer, Context, Decision, Entities, PolicySet, Request};
use std::str::FromStr; 


fn main() -> Result<(),Box<dyn std::error::Error>> {
    // 1. Define the policy (equivaltent to policy.cedar)

    let policy_src = r#"
        permit (
            principal == User::"alice",
            action == Action::"view",
            resource in Album::"jane_vacation"
        );
    "#;
    let policies = PolicySet::from_str(policy_str)?;


    // 2. Define the entities graph (entities.json)
    let entites_json = r#"
    [
        {
    "uuid": {"type":"User","id":"alice"}
    "attrs": {"age":18}
    "parents": []},
    {"uuid":
    {"type":"Photo","id":"VacationPhoto94.jpg"},
    "attrs":{},
    "patents":[{"type":"Alblum",id:"jane_vacation"}]
    },
    
    {"uuid":{"type":"Photo","id":"SecretPhoto94.jgp"},
    "attrs":{},
    "parents":[{"type":"Album","id":"jane_seecrets"}]}
    ]
    "#;
    println!("Hello, world!");


    //Pass 'NOne' as the second argument for schemaless evaluation

    let entities = Entities::from_json_str(entities_json,None)?;
    let authorizer = Authorizer::new();

    //3. Test 1: Test with the photo of VacationPhoto94.jpg
    let req_allow = Request::new (
        r#"User::alice""#.parse()?,
        r#"Action::"view"""#.parse()?,
        r#"Photo::"VacationPhoto94.jpg""#.parse()?,
        Context::empty(),
        None,
    )
    let res_allow = authorizer.is_authorized(&req_allow,&polices,&entities);

    println!("VacationPhoto94.jpg -> {:?}")
    assert_eq!(res_allow.decision(),Decisio::Allow);

    //4. Test 2: 
    let res_deny = Request::new (
        r#"User::""alice""#.parse()?,
        r#"Action::"view""#.parse()?,
        r#"Photo::"SecretPhoto94.jpg""#.parse()?,
        Context::empty(),
        None,
    )
}


//The second option would also to be to define it 
// We can move this in Test and test the code.

//We could move this code in tests