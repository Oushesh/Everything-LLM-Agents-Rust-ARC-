## Universal Agent Contract + Argue/Select
# So if we wanna build a base_agent we need to use base class


from abc import ABC, abstractmethod
from dataclass import dataclass, field 

#Goal of this class is to generate 2-3 candidate remediations grounded in policy templates, 

class BaseAgent(ABC):
    def __init__(self,agent_policy:dict,alert_policy:dict):
        self.agent_policy = agent_policy
        self.alert_policy = alert_policy

    #Definition of the methods here. Then you can decorate the entire function in you define
    # instead of string you define ActionPropsal and 
    
    @abstractmethod
    def reason_about_candidates(self,extracted:dict)->str:
        """Generate 2-3 candidate remediations grounded in policy templates"""


    def select_best(self,candidates:list[])-> str: 
        """Deterministically score and pick the safest high-scoring candidate."""
        # set of list -> makes a list unique.
        allowed_actions = set(self.agent_policy["meta"].get("")) # This is expected to be something like set([]) of actions.




# Winning points -> The advantage here by constraining the output in a form, like dataclass we 