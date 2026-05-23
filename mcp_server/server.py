"""
Aethos IPO Lifecycle MCP Server
Created by Kartik Chawda
"""
import sys
import json
import os
from adapters.data_fabric import DataFabric

class AethosServer:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(base_dir, "data")
        self.fabric = DataFabric(data_dir=data_dir)

    def run(self):
        for line in sys.stdin:
            try:
                if not line.strip(): continue
                request = json.loads(line)
                method = request.get("method")
                params = request.get("params", {})
                request_id = request.get("id")

                if method == "initialize":
                    self._send_response(request_id, {"protocolVersion": "2024-11-05", "capabilities": {"resources": {}, "prompts": {}, "tools": {}}})
                elif method == "resources/list":
                    self._send_response(request_id, {"resources": self._get_resource_definitions()})
                elif method == "resources/read":
                    self._send_response(request_id, self._handle_resource_read(params.get("uri")))
                elif method == "prompts/list":
                    self._send_response(request_id, {"prompts": self._get_prompt_definitions()})
                elif method == "prompts/get":
                    self._send_response(request_id, self._handle_prompt_get(params.get("name")))
                elif method == "tools/list":
                    self._send_response(request_id, {"tools": self._get_tool_definitions()})
                elif method == "tools/call":
                    result = self._handle_tool_call(params.get("name"), params.get("arguments", {}))
                    self._send_response(request_id, result)
                else:
                    self._send_error(request_id, -32601, f"Method {method} not found")
            except Exception as e:
                self._send_error(None, -32603, str(e))

    def _get_resource_definitions(self):
        return [
            {"uri": "aethos://fabric/bronze", "name": "Bronze Raw Zone", "description": "Immutable landing zone for heterogeneous banking data."},
            {"uri": "aethos://fabric/silver", "name": "Silver Integrity Zone", "description": "Normalized, cleaned, and validated enterprise records."},
            {"uri": "aethos://fabric/gold", "name": "Gold Strategic Zone", "description": "Business-ready aggregates and strategic deal profiles."}
        ]

    def _handle_resource_read(self, uri):
        if uri == "aethos://fabric/bronze":
            data = self.fabric._read_json("clients_raw.json", subdir="bronze")
        elif uri == "aethos://fabric/silver":
            data = self.fabric._read_json("clients_clean.json", subdir="silver")
        elif uri == "aethos://fabric/gold":
            data = self.fabric._read_json("ipo_deal_profiles.json", subdir="gold")
        else:
            return {"isError": True, "content": [{"type": "text", "text": "Resource not found"}]}
        return {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(data, indent=2)}]}

    def _get_prompt_definitions(self):
        return [
            {"name": "ipo_architect", "description": "Invokes the Strategic IPO Architect persona for deal orchestration."},
            {"name": "risk_auditor", "description": "Invokes the Compliance Auditor persona for lineage and integrity checks."}
        ]

    def _handle_prompt_get(self, name):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        skill_path = os.path.join(base_dir, "skills", f"{name.split('_')[1] if '_' in name else name}.md")
        if os.path.exists(skill_path):
            with open(skill_path, 'r') as f:
                return {"description": f"Persona: {name}", "messages": [{"role": "user", "content": {"type": "text", "text": f.read()}}]}
        return {"isError": True, "message": "Skill definition not found"}

    def _get_tool_definitions(self):
        return [
            {"name": "audit_data_lineage", "description": "Fetches end-to-end data lineage and integrity metadata.", "inputSchema": {"type": "object"}},
            {"name": "calculate_deal_complexity", "description": "Performs multi-factor scoring to determine deal risk and complexity.", "inputSchema": {"type": "object"}},
            {"name": "get_strategic_valuation_matrix", "description": "Fetches business-engineered deal profiles from the Gold tier.", "inputSchema": {"type": "object"}},
            {"name": "audit_filing_readiness", "description": "Checks deal status and legal logs for IPO filing readiness.", "inputSchema": {"type": "object"}},
            {"name": "search_kb", "description": "Searches the banking policy knowledge base.", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}}},
            {"name": "valuation_delta_check", "description": "Analyzes revenue vs. market valuation targets for deal feasibility.", "inputSchema": {"type": "object"}},
            {"name": "banker_resource_load", "description": "Monitors deal distribution across Managing Directors and Associates.", "inputSchema": {"type": "object"}},
            {"name": "perform_self_healing_audit", "description": "Detects and autonomously corrects data anomalies in the fabric.", "inputSchema": {"type": "object"}},
            {"name": "generate_oracle_report", "description": "Generates strategic IPO charts.", "inputSchema": {"type": "object", "properties": {"data_type": {"type": "string"}}}}
        ]

    def _handle_tool_call(self, name, args):
        if name == "audit_data_lineage":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.get_data_lineage(), indent=2)}]}
        elif name == "calculate_deal_complexity":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.calculate_deal_complexity(), indent=2)}]}
        elif name == "get_strategic_valuation_matrix":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.strategic_valuation_matrix(), indent=2)}]}
        elif name == "audit_filing_readiness":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.audit_filing_readiness(), indent=2)}]}
        elif name == "search_kb":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.search_kb(args.get("query", "")), indent=2)}]}
        elif name == "valuation_delta_check":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.valuation_delta_check(), indent=2)}]}
        elif name == "banker_resource_load":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.banker_resource_load(), indent=2)}]}
        elif name == "perform_self_healing_audit":
            return {"content": [{"type": "text", "text": json.dumps(self.fabric.perform_self_healing_audit(), indent=2)}]}
        elif name == "generate_oracle_report":
            return self._generate_oracle_report(args.get("data_type"))
        return {"isError": True, "content": [{"type": "text", "text": f"Tool {name} not found"}]}

    def _generate_oracle_report(self, data_type):
        if data_type == "complexity_index":
            data = self.fabric.calculate_deal_complexity()
            chart_spec = {
                "type": "bar",
                "data": {"labels": [d["company"] for d in data], "datasets": [{"label": "Complexity Score", "data": [d["complexity_index"] for d in data]}]},
                "options": {"title": {"display": True, "text": "Deal Complexity Matrix"}}
            }
            return {"content": [{"type": "text", "text": f"ORACLE_SPEC: {json.dumps(chart_spec)}"}]}
        elif data_type == "valuation_pipeline":
            data = self.fabric.valuation_delta_check()
            chart_spec = {
                "type": "line",
                "data": {"labels": [d["company"] for d in data], "datasets": [{"label": "Valuation Multiplier", "data": [d["multiplier"] for d in data]}]},
                "options": {"title": {"display": True, "text": "Valuation Multiplier Analysis"}}
            }
            return {"content": [{"type": "text", "text": f"ORACLE_SPEC: {json.dumps(chart_spec)}"}]}
        return {"isError": True, "content": [{"type": "text", "text": "Report type not implemented"}]}

    def _send_response(self, request_id, result):
        print(json.dumps({"jsonrpc": "2.0", "id": request_id, "result": result}), flush=True)

    def _send_error(self, request_id, code, message):
        print(json.dumps({"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}), flush=True)

if __name__ == "__main__":
    AethosServer().run()
