---
name: verification
description: Evaluate nontrivial HARNESS acceptance evidence, integration risks or an explicit review request. Choose a focused check or independent review when needed.
---

# Verify the final change

Main owns acceptance and requests reviews. Subagents report evidence to Main
without delegating. Use Checks and Roles in the project's `.harness/project.md`.
Apply the check scope in `AGENTS.md` to the integrated change. Reassess if
scope expands. Run the full suite if impact or coverage is uncertain.
Match final evidence to criteria, type checks and planned consumer scenarios.
Reuse results only for unchanged inputs and conditions. Resolve failures
before review. Explain skipped checks and run an alternative or document
the gap.

Compare the result with agreed decisions. Flag unapproved deviations to
Main before acceptance. In `key`, summarize significant trade-offs.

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

In `guided`, Main walks through each verified component in the main thread
after integration and any required review. Use the actual code, rationale
and test evidence. Invite questions and wait for explicit continuation
before the next component. An agent report alone cannot replace this step.
