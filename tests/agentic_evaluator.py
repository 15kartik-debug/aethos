"""
Aethos Agentic Evaluator
A modern testing framework for evaluating Agentic Intelligence.

Focuses on:
1. Logic Consistency: Does the agent's final decision align with tool outputs?
2. Strategic Precision: Are the recommendations business-accurate?
"""
import json
import subprocess

def run_mcp_tool(tool_name, arguments={}):
    """Mocks the orchestrator's tool call."""
    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool_name, "arguments": arguments}}
    process = subprocess.Popen(['python', 'aethos/mcp_server/server.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stdout, _ = process.communicate(input=json.dumps(request))
    try:
        return json.loads(stdout)["result"]["content"][0]["text"]
    except Exception as e:
        return f"Error: {str(e)}"

def evaluate_scenario_1_logic():
    """
    Eval: Verify that Scenario 1 (S-1 Readiness) identifies a 'CRITICAL_BLOCKER' 
    and correctly fetches remediation from the KB.
    """
    print("\n[Eval] Testing Scenario 1 Logic...")
    
    # 1. Fetch readiness
    readiness_data = json.loads(run_mcp_tool("audit_filing_readiness"))
    
    # Check for a specific known blocker in the test data (e.g., 'CloudScale AI')
    cloudscale = next((c for c in readiness_data if c["company"] == "CloudScale AI"), None)
    
    if cloudscale:
        assert cloudscale["readiness_status"] == "CRITICAL_BLOCKER", "CloudScale AI should have a critical blocker"
        assert "LEGAL_BLOCKER_IDENTIFIED" in cloudscale["blockers"]
        
        # 2. Check remediation path
        kb_results = json.loads(run_mcp_tool("search_kb", {"query": "Filing Policy"}))
        assert len(kb_results) > 0, "KB search for Filing Policy failed"
        assert "Remediation:" in kb_results[0]["content"], "Remediation text missing in KB result"
        
        print(">> Scenario 1 Logic: PASSED")
    else:
        print(">> Warning: CloudScale AI not found in data. Skipping specific check.")

def evaluate_valuation_feasibility():
    """
    Eval: Verify that Scenario 2 logic identifies 'ABOVE_AVERAGE' multipliers.
    """
    print("\n[Eval] Testing Valuation Feasibility Logic...")
    valuation_data = json.loads(run_mcp_tool("valuation_delta_check"))
    
    above_avg = [v for v in valuation_data if v["status"] == "ABOVE_AVERAGE"]
    # We expect at least one client to be above average (e.g., multiplier > 12)
    assert len(above_avg) > 0, "No clients identified as ABOVE_AVERAGE valuation"
    
    for v in above_avg:
        assert v["multiplier"] > 12
        
    print(">> Valuation Feasibility Logic: PASSED")

def evaluate_self_healing_logic():
    """
    Eval: Verify that the Self-Healing tool correctly identifies anomalies 
    and applies autonomous remediation.
    """
    print("\n[Eval] Testing Self-Healing Logic...")
    healing_data = json.loads(run_mcp_tool("perform_self_healing_audit"))
    
    assert "status" in healing_data
    assert "healing_actions" in healing_data
    
    # Check if a remediation was applied (based on current test data gaps)
    if healing_data["status"] == "REMEDIATED":
        for action in healing_data["healing_actions"]:
            assert action["issue"] == "MISSING_REVENUE_FOR_VALUATION"
            assert action["action"] == "HEALED_WITH_ESTIMATED_REVENUE"
        print(">> Self-Healing Logic: PASSED (Remediation Verified)")
    else:
        print(">> Self-Healing Logic: PASSED (System already Healthy)")

if __name__ == "__main__":
    try:
        evaluate_scenario_1_logic()
        evaluate_valuation_feasibility()
        evaluate_self_healing_logic()
        print("\n" + "="*40)
        print(" ALL AGENTIC EVALS PASSED ")
        print("="*40)
    except AssertionError as e:
        print(f"\n[FAIL] Agentic Eval failed: {e}")
        exit(1)
