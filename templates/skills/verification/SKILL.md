---
name: verification
description: Evaluate nontrivial HARNESS acceptance evidence, integration risks or an explicit review request. Choose a focused check or independent review when needed.
---

# Verify the final change

Main owns acceptance and requests reviews. Subagents report evidence to Main
without delegating. Use Checks and Roles in the project's `.harness/project.md`.
Match criteria to evidence on final code, including applicable type checks and
the planned integration scenario. Reuse results only for unchanged code and
conditions. Resolve failures before review. For skipped checks identify the
reason and run an alternative or document the gap.

## Choose one route by highest remaining risk

- **Local and verified.** Accept directly.
- **Specific doubt.** Give the verifier a focused question, contract, paths
  and observed behavior. Ask for counterexamples beyond the hypothesis.
  Main must request `high` for this check if it crosses module boundaries
  or tests a complex invariant such as preserving totals across partial
  retries. For a simple lookup, Main may use `medium` where supported.
- **High impact or questionable framing.** For permissions, payments, irreversible
  migrations and comparable risks, give the reviewer a fresh context with the
  original requirement, criteria, accepted decisions, comparison base and final
  diff scope. Exclude discussion history and participants' conclusions.
  Keep the reviewer default for independent review. High impact alone
  does not trigger expert diagnosis.

Pass the conversation language to any agent. Avoid sequential reviews by default.
When independent review is unavailable, perform the available checks and report
the gap. After fixes, recheck affected behavior and dependencies. Repeat a full
review only for a material change in risk.

Never count FAIL or NOT RUN as success. Keep blockers open. Record the route,
outcome, residual risk and any escalation reason in progress.
