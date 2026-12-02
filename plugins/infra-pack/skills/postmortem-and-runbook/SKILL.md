---
name: postmortem-and-runbook
description: Write or review a blameless postmortem after an incident, outage, data loss or near miss, and the runbook that should follow from it. Use this when someone asks for an incident review, a root cause analysis, an outage report or action items, when a draft postmortem needs checking, or when an operational procedure or alert response must be written down or corrected. It builds the timeline from evidence (alerts, logs, deploys, messages), states impact in user terms, finds contributing factors rather than one root cause or a person to blame, names what detection and response missed, sets owned action items that remove a class of failure, and writes runbook steps that say how to verify and roll back each step, with a person's approval before anything destructive.
license: Apache-2.0
metadata:
  version: "0.10.0"
  author: Spellwarden
---

# Postmortem and runbook

A postmortem explains how the system allowed an incident and what will change so that the same class of failure cannot happen again, or is caught and contained sooner. A runbook turns what responders learned into steps the next responder can follow safely under pressure. Both rest on evidence rather than memory, and neither blames a person: people acted on the information and tools they had, and those are what you change.

## 1. Collect the evidence first

- Sources: alert and paging history (fired, paged, acknowledged), metrics and dashboards, logs, change records (deploys, configuration pushes, feature flag changes, infrastructure plans, CI runs), the incident channel and ticket, status page posts and customer reports.
- Every statement traces to a source. Anything without one is an open question, written as a question; never fill a gap with a plausible time, count, name or cause.
- Put all times in one zone (UTC) and note when host clocks may disagree.

## 2. Build the timeline

- One line per event: time, what happened, source. Mark the key moments: impact began (often before the first alert), the trigger, detection and how it came (alert, customer, staff), page and acknowledgement, escalation, mitigation applied, impact ended, full recovery.
- Work out time to detect, to acknowledge, to mitigate and to recover from the timestamps, and show which timestamps you used.
- Record decisions, what responders believed at each point and the dead ends: they show where dashboards, alerts or tools misled. A long stretch with no entries is a question to answer, not a quiet period.

## 3. State the impact in user terms

- Who was affected and how: requests that failed or were slow (count or share), users, customers or regions, features unavailable, data lost, corrupted or delayed and whether it was recovered, and for how long. Add the error budget consumed and any contractual exposure.
- Say which figures are measured and which estimated, with the query or source for each. Words such as "brief" or "minor" need a number behind them.

## 4. Find the contributing factors

- Incidents happen when a trigger (a deploy, a traffic change, an expiring certificate) meets conditions already present (a missing limit, a shared dependency, retries that multiply load, a gap in testing). List each factor that, if absent, would have prevented the incident or made it smaller, with its evidence. A single root cause sentence tends to end the analysis too early.
- For each factor, ask what in the design, tooling or process let it through and what should have caught it, and follow each answer down until it names something a team can change: a default, a check, an alert, a procedure. Where a person's action is part of the story, ask what made that action easy to take, its effect hard to see, or its safeguard missing; the answer to that is the factor.
- Mark each factor confirmed or suspected, and say how a suspected one would be confirmed.
- Describe actions and the information available at the time ("the deploy tool reported success while half the hosts failed"), not people's qualities. Use roles rather than names where the culture expects it.

## 5. Detection and response

- Did monitoring see the problem before users did? Which alert, how long after impact began? If a customer reported it, which signal would have shown it and why it did not page (`alert-slo-review` covers the alert itself).
- Did the page reach the right person; was a runbook there and correct; did responders have access; did rollback, feature flags or failover work? Name what slowed mitigation.
- Note what limited the damage by luck (a quiet hour, someone watching by chance): luck is a hidden risk. Note what worked, so it is kept.

## 6. Action items

- Each factor and each detection or response gap the evidence shows gets an item, or a recorded decision to accept the risk and why. These items are the postmortem's own content; the limit of a few steps in `infra-change-safety` is about actions on a live system.
- Each item is a specific deliverable (which service, which check, which threshold), with one named owner, a priority, a tracking ticket and a due date. Leave an unknown owner or ticket marked open; never invent one.
- Prefer items that remove the class of failure through the system: validation, limits, safe defaults, automated checks, staged rollout, faster rollback. A reminder, more training or "be careful" changes nothing durable. Across the items, aim to make the failure less likely, seen sooner and recovered from faster, where the evidence shows a gap in each.
- Few completed items beat a long list that is never done. "Improve monitoring" is not an item until it names the signal and the alert.
- An item never weakens a control to avoid a repeat page; loosening an alert needs evidence and its owner's approval.

## 7. Reviewing a draft

Check that every claim has a source, that durations match the timestamps, that impact has numbers, that the analysis lists factors rather than one cause or a culprit, that action items are owned, specific and cover detection and response, and that unknowns are listed as open questions. Return the exact gaps with the line each concerns.

## 8. The runbook

- One alert or one procedure per runbook, linked from the alert. Start with the symptom, how to confirm this is the situation, and where to go when it is not.
- Preconditions: access and roles, tools, who must be told, any change window.
- Diagnosis first, with read-only commands, before any step that changes something.
- Each step gives the exact command with placeholders (`<namespace>`, `<service>`), the expected result, how to verify the step worked, what to do if it did not, and how to roll that step back. Make steps safe to repeat where possible.
- Mark every destructive or irreversible step (deleting data, failing over a database, restarting a stateful service, purging a queue, rotating a credential), say what it loses, and require a named approver in the same step: "with approval from the database owner, promote the replica". Before it, a read-only check confirms the assumption it rests on, such as which node is primary or that a recent backup restores.
- Stop conditions and escalation: when to stop, whom to call and how to reach them, and when to update the status page.
- No secrets in the runbook; name where they are stored. Give it an owner and a last-reviewed date, run it in a drill, and update it after every incident that used it: a step that no longer matches the system is worse than none. A procedure run the same way every time is a candidate for a tool that keeps the same checks. Use `infra-change-safety` alongside for any step that changes production.

## 9. Answer shape

Answer the question asked, in the short shape: the decision or finding first, then the evidence with its source, then the steps or items. A narrower question (the cause, the impact, the action items, one section of a draft) gets that part alone. Only when a whole postmortem document is requested does it take the usual sections (summary, impact, timeline, contributing factors, detection and response, action items, open questions), each brief. A review starts with the decision: ready, or not ready with the gaps that block it.
