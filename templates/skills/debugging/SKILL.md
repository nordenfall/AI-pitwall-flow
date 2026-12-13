---
name: debugging
description: Diagnose an unexplained HARNESS failure, intermittent regression or conflicting evidence. Skip routine fixes with a known cause.
---

# Isolate the failure

Use Checks and Records in the project's `.harness/project.md`. Work within
the current role's permissions. Only Main delegates or updates project records.

1. Capture the smallest reproducing input, command, expected and observed
   behavior, environment and relevant baseline. Separate a failing setup from
   a failing assertion. For intermittent behavior, record frequency and
   conditions. Inspect relevant log ranges and look up pitfalls by symptom.
2. Trace the first point where data diverges from the contract. List plausible
   causes and predict how each changes one observable result. Vary one input
   or condition at a time. Preserve evidence and avoid speculative edits.
3. Run the cheapest safe check that distinguishes the hypotheses within
   your permissions. Reuse existing evidence. If blocked, send the owner
   the reproduction, findings and next check. Fix setup only within scope.
4. If evidence conflicts or multiple causes remain plausible, Main considers
   expert analysis only when uncertainty blocks a decision and no cheap check remains.
   Seek missing inputs directly. If independent reasoning can help, give the
   reviewer the facts, tested hypotheses and conversation language. Main must
   request `xhigh` for this investigation only when supported and allowed.
   Report unavailable review. Retry count alone never justifies escalation.
5. Main runs any proposed distinguishing check when permitted. If inconclusive,
   name the missing observation and keep the issue open. Once confirmed, cover
   the regression, fix the cause, rerun the reproduction and check affected
   consumers. Resume work. Report reusable pitfalls to Main with symptoms.
