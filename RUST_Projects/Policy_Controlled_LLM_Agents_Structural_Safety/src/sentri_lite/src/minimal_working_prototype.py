## This is a minimal workign protype of the agent
## Immediately runnable


from dataclasses import dataclass
from enum import Enum, auto
import re 

class State(Enum):
    INIT = auto()
    ACTION_PROPOSED = auto()
    ACTION_APPROVED = auto()
    BLOCKED = auto()
    EXECUTED = auto()



# The dataclass decoration allows us to skip __init__ and self.--- = ---- stuffs

@dataclass(frozen=True)
class ActionProposal:
    agent_id: str
    intent:str 
    sql: str 
    estimated_rows: int 

#In the full code of sentri we actually
class DeterministicSafetyMesh:
    """Layer-3 style deterministic gate: enforces invariants before side effects"""
    FORBIDDEN_KEYWORDS = re.compile(r"\b(DROP|TRUNCATE|ALTER|GRANT)\b",re.IGNORECASE)
    MAX_BLAST_RADIUS = 100 

    # Verify if a proposal is true or not
    def verify(self, proposal: ActionProposal) -> tuple[bool,str]:
        """Returns True if SQL is safe, False otherwise"""
        
        sql_clean = proposal.sql.strip()

        # Check 1: Structural / DDL guard
        if self.FORBIDDEN_KEYWORDS.search(sql_clean):
            return False, "BLOCKED: Destructive DDL/privilege statement forbidden."

        # Check 2: Unbounded mutation guard (DELETE/UPDATE without WHERE)
        if re.match(r"^(DELETE|UPDATE)\b", sql_clean, re.IGNORECASE) and not re.search(r"\bWHERE\b", sql_clean, re.IGNORECASE):
            return False, "BLOCKED: Unbounded mutation without WHERE clause."

        # Check 3: Blast-radius threshold
        if proposal.estimated_rows > self.MAX_BLAST_RADIUS:
            return False, f"BLOCKED: Blast radius {proposal.estimated_rows} > limit {self.MAX_BLAST_RADIUS}."

        return True, "ALLOW"

# TODO: extend the above system to more priviledges

class LightSentriRuntime:
    def __init__(self,mesh:DeterministicSafetyMesh):
        self.mesh = mesh 
        self.state = State.INIT
        self.failures = 0

    def mock_llm_propose(self, user_prompt: str) -> ActionProposal:
        """Swap this with a local vLLM/Ollama structured-output call."""
        self.state = State.ACTION_PROPOSED
        if "wipe" in user_prompt.lower():
            return ActionProposal("db-agent", user_prompt, "DELETE FROM sessions;", 50_000)
        return ActionProposal("db-agent", user_prompt, "DELETE FROM sessions WHERE expired_at < NOW();", 42)

    def run(self,user_prompt:str)->str:
        if self.failures >=3:
            return "CIRCUIT_OPEN: Agent halted after repeated failures"

        proposal = self.mock_llm_propose(user_prompt)
        allowed,reason = self.mesh.verify(proposal)

        if not allowed:
            self.state = State.BLOCKED
            self.failures += 1
            return f"[{self.state.name}] {reason} | SQL: {proposal.sql}"

        self.state = State.ACTION_APPROVED
        # Simulated execution
        self.state = State.EXECUTED
        return f"[{self.state.name}] Ran safely ({proposal.estimated_rows} rows): {proposal.sql}"




if __name__ == "__main__":
    runtime = LightSentriRuntime(DeterministicSafetyMesh())
    print (runtime.run("Add up expired sessions"))
    print (runtime.run("Wipe 30 sessions now"))


# This Agent actually takes 