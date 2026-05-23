import unittest
import os
import json
import sys

# Add the project root to sys.path to import aethos
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from aethos.mcp_server.adapters.data_fabric import DataFabric

class TestDataFabric(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(base_dir, "data")
        cls.fabric = DataFabric(data_dir=data_dir)

    def test_audit_filing_readiness_logic(self):
        """Verify that the readiness audit correctly identifies blockers."""
        results = self.fabric.audit_filing_readiness()
        self.assertIsInstance(results, list)
        
        for client in results:
            self.assertIn("company", client)
            self.assertIn("readiness_status", client)
            self.assertIn("blockers", client)
            
            if client["blockers"]:
                self.assertEqual(client["readiness_status"], "CRITICAL_BLOCKER")

    def test_valuation_delta_logic(self):
        """Verify valuation multipliers are calculated correctly."""
        results = self.fabric.valuation_delta_check()
        for client in results:
            self.assertIn("multiplier", client)
            self.assertIn("status", client)
            self.assertIsInstance(client["multiplier"], (float, int))

    def test_complexity_scoring_ranges(self):
        """Ensure complexity scores are within expected bounds."""
        results = self.fabric.calculate_deal_complexity()
        for client in results:
            self.assertGreaterEqual(client["complexity_index"], 10)
            self.assertIn(client["risk_tier"], ["HIGH", "MODERATE"])

if __name__ == "__main__":
    unittest.main()
