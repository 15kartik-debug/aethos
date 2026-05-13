"""
Aethos IPO Lifecycle Data Fabric
Created by Kartik Chawda

Provides deep business intelligence, data lineage audits, and 
multi-factor strategic checks for Investment Banking.
"""
import json
import os

class DataFabric:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir

    def _read_json(self, filename, subdir=None):
        base = os.path.join(self.data_dir, subdir) if subdir else self.data_dir
        path = os.path.join(base, filename)
        return json.load(open(path, 'r')) if os.path.exists(path) else []

    def audit_filing_readiness(self):
        """[Structural Tier] Checks deal logs and client status."""
        clients = self._read_json("clients_clean.json", subdir="silver")
        logs = self._read_json("deal_logs.json", subdir="raw")
        
        readiness = []
        for client in clients:
            client_logs = [l for l in logs if l["company"] == client["company_name"]]
            flags = [l for l in client_logs if "FLAGGED" in l["status"]]
            
            status = "READY_FOR_FILING" if not flags and client["deal_stage"] == "FILING_PREP" else "DUE_DILIGENCE_REQUIRED"
            if flags: status = "CRITICAL_BLOCKER"
            
            readiness.append({
                "company": client["company_name"],
                "readiness_status": status,
                "audit_timestamp": "2026-05-05"
            })
        return readiness

    def get_data_lineage(self):
        """[Integrity Tier] Returns the end-to-end data processing lineage."""
        return self._read_json("lineage.json")

    def calculate_deal_complexity(self):
        """
        [Strategic Tier] Multi-factor Scoring.
        Complexity = f(Revenue, Sector, Current Flags).
        """
        clients = self._read_json("clients_clean.json", subdir="silver")
        logs = self._read_json("deal_logs.json", subdir="raw")
        
        complexity_report = []
        for client in clients:
            base_score = 10
            # Sector Weighting
            if client["sector"] == "Technology": base_score += 20
            if client["sector"] == "Healthcare": base_score += 15
            
            # Volume Weighting
            if int(client["annual_revenue"]) > 400: base_score += 30
            
            # Risk Weighting (from logs)
            client_logs = [l for l in logs if l["company"] == client["company_name"]]
            base_score += (len(client_logs) * 5)
            
            complexity_report.append({
                "company": client["company_name"],
                "complexity_index": base_score,
                "risk_tier": "HIGH" if base_score > 50 else "MODERATE"
            })
        return complexity_report

    def strategic_valuation_matrix(self):
        """[Gold Tier] Returns business-engineered deal profiles."""
        return self._read_json("ipo_deal_profiles.json", subdir="gold")

    def valuation_delta_check(self):
        """[Strategic Tier] Analyzes revenue vs. market valuation targets."""
        clients = self._read_json("clients_clean.json", subdir="silver")
        valuations = self._read_json("ipo_valuation.json")
        
        delta_report = []
        for val in valuations:
            client = next((c for c in clients if c["company_name"] == val["company"]), None)
            if client:
                revenue = int(client["annual_revenue"])
                multiplier = val["target_valuation"] / revenue if revenue > 0 else 0
                delta_report.append({
                    "company": val["company"],
                    "multiplier": round(multiplier, 2),
                    "status": "ABOVE_AVERAGE" if multiplier > 12 else "MARKET_ALIGNED"
                })
        return delta_report

    def banker_resource_load(self):
        """[Resource Tier] Monitors deal distribution across bankers."""
        logs = self._read_json("deal_logs.json", subdir="raw")
        
        resource_map = {}
        for log in logs:
            banker = log.get("banker", "Unassigned")
            resource_map[banker] = resource_map.get(banker, 0) + 1
            
        return [{"banker": k, "active_deals": v} for k, v in resource_map.items()]
