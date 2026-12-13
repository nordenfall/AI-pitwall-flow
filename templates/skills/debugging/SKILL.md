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
3. If blocked, return a reproduction to the owner. Fix environment issues only
   within authority. If evidence contradicts the contract or multiple causes
   still fit, Main requests separate expert analysis from the reviewer under
   Roles when available and permitted. Supply facts, tested hypotheses and
   conversation language. Main must request `xhigh` for this expert
   investigation only, when supported and consistent with user settings.
   If delegation is unavailable, Main runs the distinguishing check and
   reports the missing independent analysis.
   A retry count alone never justifies escalation.
4. Run the distinguishing test. If inconclusive, report the missing observation
   and keep the issue open. Once confirmed, cover the regression, correct the
   cause, rerun the reproduction and check affected consumers. Resume the
   interrupted step. Report a reusable pitfall to Main with its symptom.
