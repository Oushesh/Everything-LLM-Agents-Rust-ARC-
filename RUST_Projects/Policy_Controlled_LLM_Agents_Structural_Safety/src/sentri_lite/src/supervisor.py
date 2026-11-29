## Deterministic Router -- Zero LLM (For now we dont use LLM to decide)

## Here we are using regex. Regex Matching
   
from Policy_Controlled_LLM_Agents_Structural_Safety.src.sentri_lite.src.policy_loader import load_all_policies
import re
from agents.storage_agent import StorageAgent
from agents.session_agent import SessionAgent

# Register the agents here

AGENT_REGISTRY = {
    "storage_agent": StorageAgent,
    "session_agent": SessionAgent,
}

# Define the Supervisor and how does it work here

class DeterministicSupervisor:
    def __init__(self,policies:dict):
        self.policies = policies
    
    def route(self,alert_text:str):
        for route in self.policies["routing"]["meta"]["routes"]:
            alert_type = route["alert_type"]
            agent_name = route["agent"]
            alert_policy = self.policies["alerts"][alert_type] # you could make the code better with try -> .get("key",None) or so to avoid code creashing in case the .yml file is not properly formatted.
            pattern = alert_policy["sections"]["Pattern"]


            #Use Regex match to compare
            match = re.search(pattern, alert_text,re.IGNORECASE) #make capital letters insensitive

            # Once we have the match we can sue the name to save which agent to call.re
            # Once we have the match we have to call the agent to take action
            if match:
                agent_type = AGENT_REGISTRY[agent_name]
                agent = agent_type(
                    agent_policy = self.policies["agents"][agent_name],
                    alert_policy = alert_policy,
                )
                return agent,alert_policy,match.groupdict()

            
        raise ValueError(f"No Deterministic route matched dict: {alert_text!r}")


"""
# Define another class here

class LLMSupervisor:
    def __init__(self,policies:dict):
        self.policies = policies
        self.llm = LLM() #Which arguments go in and out from the llm call? and we also .
"""