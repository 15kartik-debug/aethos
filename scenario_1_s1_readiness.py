"""
Scenario 1: The S-1 Filing Readiness Sprint
Orchestrated by Aethos Strategic Architect

Problem: Detect critical legal blockers before a scheduled SEC meeting.
Solution: Run audit_filing_readiness and cross-reference with Filing Policy.
"""
import subprocess
import json
import time

def run_mcp_tool(tool_name, arguments={}):
    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool_name, "arguments": arguments}}
    process = subprocess.Popen(['python', 'mcp_server/server.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stdout, _ = process.communicate(input=json.dumps(request))
    try:
        return json.loads(stdout)["result"]["content"][0]["text"]
    except: return "No data"

def main():
    print("\n" + "!"*80)
    print(" AETHOS STRATEGIC PLAYBOOK: SCENARIO 1 (S-1 FILING READINESS)")
    print("!"*80)
    time.sleep(1)

    print("\n[Step 1] Running Multi-Tier Readiness Audit...")
    readiness_data = json.loads(run_mcp_tool("audit_filing_readiness"))
    
    blockers_found = False
    for client in readiness_data:
        print(f">> Client: {client['company']} | Status: {client['readiness_status']}")
        if client['blockers']:
            blockers_found = True
            print(f"   [!] BLOCKERS DETECTED: {', '.join(client['blockers'])}")
            
            # Step 2: Cross-reference with KB for remediation
            print(f"   [Action] Fetching remediation steps from Aethos Knowledge Base...")
            kb_results = json.loads(run_mcp_tool("search_kb", {"query": "Filing Policy"}))
            
            if kb_results:
                remediation = kb_results[0]['content'].split("Remediation: ")[1]
                print(f"   [Remediation] {remediation}")
            else:
                print("   [Remediation] No specific policy found. Escalating to General Counsel.")

    if not blockers_found:
        print("\n[Outcome] All clients in Filing Prep are clear. SEC Meeting Proceeding as scheduled.")
    else:
        print("\n[Outcome] CRITICAL: Filing blockers identified. Alerting Managing Directors.")

    print("\n" + "!"*80)
    print(" SCENARIO COMPLETE: Deal Intelligence Delivered")
    print("!"*80 + "\n")

if __name__ == "__main__":
    main()
