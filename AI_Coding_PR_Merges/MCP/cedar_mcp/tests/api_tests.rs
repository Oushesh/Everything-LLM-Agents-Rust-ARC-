use cedar_policy::Decision;
use cedar_mcp::evaluate_photo_access;  


// 2. Write your tests right here first!
#[test]
fn test_allow_vacation_photo() {
    let decision = evaluate_photo_access("VacationPhoto94.jpg").unwrap();
    assert_eq!(decision, Decision::Allow);
}

#[test]
fn test_deny_secret_photo() {
    let decision = evaluate_photo_access("SecretPhoto94.jpg").unwrap();
    assert_eq!(decision, Decision::Deny);
}
