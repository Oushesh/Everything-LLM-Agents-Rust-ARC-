@id("permit-senior-low-medium")
permit (
    principal in Role::
    action == Action::"merge",resource
)
when {["low,medium"].contains(resource.risk) }

@id("permit-bot-low")
permit (principal in Role:: )
when {}


@id ()
forbid (principal, action == Action::"merge",
resource)
when {}
unless {}