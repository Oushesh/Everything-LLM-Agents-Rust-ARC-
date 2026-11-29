## tests/test_sagety_mesh.py

import sys
import unittest
from pathlib import Path 

from policy_loader import load_all_policies
from supervisor import DeterministicSupervisor
from safety_mesh import SafetyMesh
from executor import Executor
from agents.base_agent import ActionProposal


class TestSentriLite(unittest.TestCase):
    def setup(self):
        self.policies =  #TODO: load all the policies here
        self.supervisor = DeterministicSupervisor(self.policies)
        self.mesh = SafetyMesh(max_failures=3)
        self.executor = Executor(self.mesh)

    def test_dev_tablespace_auto_executes(self):
        pass 
        # TODO: complete

    def test_prod_high_risk_requires_approval(self):
        pass 
        # TODO: complete

    def test_gate1_blocks_protected_user_and_oversized_datafile(self):
        pass 
        # TODO: complete
    
    def test_gate2_conflict_lock_and_gate5_missing_rollback(self):
        pass 
        # TODO: complete

    def test_auto_rollback_and_gate4_circuit_breakter(self):
        pass 
        # TODO: complete

    if __name__ == "__main__":
        unittest.main(verbosity=2)
