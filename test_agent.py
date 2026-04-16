"""
Test the agentic system with multi-step reasoning
"""
from src.agent_system import HealthcareAgent

print("=" * 60)
print("TESTING AGENTIC SYSTEM - Multi-Step Reasoning")
print("=" * 60)

# Create agent
agent = HealthcareAgent()

# Test query
query = "Which services have critical capacity shortages and what should we do?"

print(f"\nQuery: {query}\n")

# Run agent
state = agent.run(query)

print("\n" + "=" * 60)
print("AGENT EXECUTION COMPLETE")
print("=" * 60)

print(f"\n✅ Total Steps Executed: {len(state['step_traces'])}")
print(f"✅ Total Citations: {len(state['citations'])}")
print(f"✅ Service Gaps Detected: {len(state['detected_gaps'])}")
print(f"✅ Anomalies Detected: {len(state['detected_anomalies'])}")

print("\n" + "=" * 60)
print("STEP TRACES")
print("=" * 60)

for trace in state['step_traces']:
    print(f"\nStep {trace['step']}: {trace['action']}")
    print(f"  Input: {trace['input'][:100]}...")
    print(f"  Output: {trace['output']}")
    print(f"  Citations: {trace['citations']}")

print("\n" + "=" * 60)
print("FINAL ANSWER")
print("=" * 60)
print(state['final_answer'])

print("\n" + "=" * 60)
print("TEST RESULT: ✅ PASSED" if len(state['step_traces']) == 5 else "TEST RESULT: ❌ FAILED")
print("=" * 60)
