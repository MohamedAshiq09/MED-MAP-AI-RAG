"""
Test Citations System
"""
from src.agent_system import HealthcareAgent

print("=" * 60)
print("TESTING CITATIONS SYSTEM")
print("=" * 60)

# Run agent
agent = HealthcareAgent()
query = "Which services need urgent attention?"

print(f"\nQuery: {query}\n")
state = agent.run(query)

# Test row-level citations
print("\n" + "=" * 60)
print("TEST 1: Row-Level Citations")
print("=" * 60)

print(f"\n✅ Total citations: {len(state['citations'])}")

# Group by step
citations_by_step = {}
for citation in state['citations']:
    step = citation['step']
    if step not in citations_by_step:
        citations_by_step[step] = []
    citations_by_step[step].append(citation)

for step, cites in sorted(citations_by_step.items()):
    print(f"\nStep {step}: {len(cites)} citations")
    if cites and len(cites) > 0:
        print(f"   Example: {list(cites[0].keys())}")

# Test step-level tracing
print("\n" + "=" * 60)
print("TEST 2: Step-Level Tracing")
print("=" * 60)

print(f"\n✅ Total steps traced: {len(state['step_traces'])}")

for trace in state['step_traces']:
    print(f"\nStep {trace['step']}: {trace['action']}")
    print(f"   Input: {trace['input'][:50]}...")
    print(f"   Output: {trace['output'][:80]}...")
    print(f"   Citations: {trace['citations']}")

print("\n" + "=" * 60)
test_passed = len(state['citations']) > 0 and len(state['step_traces']) == 5
print("TEST RESULT: ✅ PASSED" if test_passed else "TEST RESULT: ❌ FAILED")
print("=" * 60)
