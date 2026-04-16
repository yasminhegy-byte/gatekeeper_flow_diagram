#!/usr/bin/env python3
"""
Gatekeeper Pipeline Logic Flow Diagram
This script visualizes the decision tree for job execution
"""

def print_gatekeeper_flow():
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                     GATEKEEPER PIPELINE LOGIC FLOW                            ║
╚═══════════════════════════════════════════════════════════════════════════════╝

                                  TRIGGER: Push to Repository
                                           │
                                           ▼
                          ┌─────────────────────────────────┐
                          │ JOB 1: Linter (Lightweight)     │
                          │ • Run flake8                    │
                          │ • Run pylint                    │
                          └──────────┬──────────────────────┘
                                     │
                          ┌──────────▼──────────┐
                          │ Did Linter PASS?    │
                          └─────┬────────────┬──┘
                                │ YES        │ NO
                                │            │
                       ┌────┐   │    ┌──────▼──────────────┐
                       │    │   │    │ STOP: Fail Pipeline  │
                       │    ▼   │    │ (All jobs fail)      │
                       │ PASS   │    └─────────────────────┘
                       │    │   │
                       └────┴───▼───────────────────┐
                               │                   │
              ┌────────────────▼────────────────────▼──────┐
              │ GATEKEEPER: Check Train Job Conditions     │
              │ (All must be TRUE to proceed)              │
              └─┬──────────┬──────────┬────────────────────┘
                │          │          │
         Condition 1   Condition 2  Condition 3
         ┌─────────┐  ┌─────────┐  ┌──────────┐
         │ Depends │  │ Branch  │  │ Keyword  │
         │ Linter? │  │ = main? │  │ [run-   │
         │         │  │         │  │  train] │
         └────┬────┘  └────┬────┘  └────┬────┘
              │            │            │
           ✅ YES         ✅ YES       ✅ YES
              │            │            │
              └────────┬───┴────┬──────┘
                       │        │
            ┌──────────▼───┐    │
            │ All TRUE?    │    │
            └──┬────────┬──┘    │
               │        │       │
           YES │        │ NO    │
               │        │       │
               │     ┌──▼───────▼────────┐
               │     │ JOB 2: SKIPPED ⊘  │
               │     │ (One or more      │
               │     │  conditions false)│
               │     └───────┬───────────┘
               │             │
        ┌──────▼─────────┐   │        ┌──────────────────┐
        │ JOB 2: Train   │   │        │ USER EXPECTATION │
        │ (GPU Job)      │   │        │                  │
        │ • Checkout     │   │        │ Commit without   │
        │ • Setup Python │   │        │ [run-train]:     │
        │ • Dependencies │   │        │ TRAIN JOB        │
        │ • Train model  │   │        │ SKIPPED ⊘        │
        │ • Log errors   │   │        │                  │
        └──┬─────────────┘   │        │ Cost saved: $10  │
           │                 │        │                  │
           ▼                 │        └──────────────────┘
    ┌──────────────┐         │
    │ Did Train    │         │
    │ FAIL?        │         │
    └─┬──────┬─────┘         │
      │ YES  │ NO            │
      │      │               │
    ┌─▼─────▼────────────┐   │
    │ FAILURE STEP:      │   │
    │ Upload error_logs  │   │
    │ to artifacts       │   │
    │ if: failure()      │   │
    └──┬────────────┬────┘   │
       │            │        │
       └────┬───────┴────┬───┘
            │            │
            ▼            ▼
    ┌──────────────────────────────────┐
    │ CLEANUP STEP:                    │
    │ Clean temporary cloud volumes    │
    │ if: always() ← Always runs!      │
    │                                  │
    │ ✓ Runs on success                │
    │ ✓ Runs on failure                │
    │ ✓ Runs on skip                   │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ WORKFLOW COMPLETE                │
    │ Resources cleaned up             │
    │ Logs preserved (if failure)      │
    │ Pipeline summary available       │
    └──────────────────────────────────┘


╔═══════════════════════════════════════════════════════════════════════════════╗
║                        GATEKEEPER CONDITIONS MATRIX                           ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Scenario Analysis:

┌─────────────────────────────────────────────────────────────────────────────┐
│ Scenario 1: Regular update (no [run-train])                                │
├─────────────────────────────────────────────────────────────────────────────┤
│ Branch:           main          ✓                                           │
│ Linter Status:    PASSING       ✓                                           │
│ Commit Message:   "Update doc"  ✗ Missing [run-train]                      │
│ ─────────────────────────────────                                          │
│ Result:           TRAIN SKIPPED ⊘               Cost: $0                   │
│ Reason:           Condition 3 failed                                       │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ Scenario 2: Explicit training request                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│ Branch:           main                        ✓                             │
│ Linter Status:    PASSING                     ✓                             │
│ Commit Message:   "Train model [run-train]"   ✓                             │
│ ─────────────────────────────────────────────                              │
│ Result:           TRAIN EXECUTES ✓            Cost: $10                    │
│ Duration:         ~5 minutes                                               │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ Scenario 3: Feature branch attempt                                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ Branch:           features/new-model  ✗ Not main                           │
│ Linter Status:    PASSING             ✓                                    │
│ Commit Message:   "Test [run-train]"  ✓                                    │
│ ─────────────────────────────────────                                      │
│ Result:           TRAIN SKIPPED ⊘     Cost: $0                             │
│ Reason:           Condition 2 failed (branch protection)                   │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ Scenario 4: Code quality failure                                           │
├─────────────────────────────────────────────────────────────────────────────┤
│ Branch:           main           ✓                                          │
│ Linter Status:    FAILING        ✗ Code quality issues                     │
│ Commit Message:   "Script [run-train]"  ✓                                  │
│ ─────────────────────────────────── ─                                      │
│ Result:           PIPELINE FAILS  ✗  Cost: $0                              │
│ Reason:           Condition 1 failed (linter dependency not met)           │
└─────────────────────────────────────────────────────────────────────────────┘


╔═══════════════════════════════════════════════════════════════════════════════╗
║                          KEY DESIGN PRINCIPLES                                ║
╚═══════════════════════════════════════════════════════════════════════════════╝

1. DEPENDENCY-DRIVEN (Linter First)
   └─ Ensures code quality gate before expensive compute
   └─ Fast feedback on syntax/style issues
   └─ Cost: ~$0, ~30 seconds

2. BRANCH-RESTRICTED (Main Only)
   └─ Prevents accidental GPU allocation from feature branches
   └─ Enforceable code review requirement
   └─ Enables CI/CD best practices

3. INTENT-BASED (Explicit Keyword)
   └─ Requires developer to explicitly request expensive resources
   └─ Prevents "oops, didn't mean to trigger that" scenarios
   └─ Creates audit trail (commit message = intent record)

4. FAILURE-RESILIENT (Artifact Preservation)
   └─ Failed runs preserve diagnostic information
   └─ Debugging without re-running expensive job
   └─ Enables root cause analysis

5. GUARANTEED CLEANUP (Always Runs)
   └─ Resources always freed regardless of outcome
   └─ Prevents orphaned cloud resources
   └─ Ensures consistent state for next run


═══════════════════════════════════════════════════════════════════════════════════
""")

if __name__ == "__main__":
    print_gatekeeper_flow()
    print("\n✓ This diagram is generated by this script.")
    print("✓ Run with: python3 gatekeeper_flow_diagram.py")
    print("✓ Or read the GATEKEEPER_DEMONSTRATION.md for more details")
