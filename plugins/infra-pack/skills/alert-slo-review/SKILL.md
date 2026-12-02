---
name: alert-slo-review
description: Review alert rules, SLOs, error budgets and paging configuration in Prometheus, Alertmanager, Grafana or a similar stack. Use this when an alert rule, recording rule, SLO, notification route, escalation policy or silence is added or changed, when on-call is flooded by noisy or flapping pages, when an incident was missed or reported by users first, or when someone proposes raising a threshold, silencing or deleting an alert. It checks that pages fire on symptoms users feel, how SLIs and targets are chosen, burn-rate alerts over more than one window, thresholds and durations, behaviour when data is missing, label cardinality, routing, escalation and silences. Weakening an alert needs a reason in evidence and a person's approval.
license: Apache-2.0
metadata:
  version: "0.10.0"
  author: Spellwarden
---

# Alert and SLO review

A page wakes a person, so it must mean that users are being hurt, or soon will be, and that a human has to act now. Everything else belongs in a ticket, on a dashboard, or nowhere. Review alerts and SLOs for three things: they catch real harm quickly, they stay quiet otherwise, and they reach someone who can act.

## 1. Page on symptoms

- A paging alert tracks what users experience: errors, latency, availability, and for pipelines the freshness and completeness of their output. Cause signals (CPU high, a pod restarted, a disk 70% full) go to dashboards or tickets, unless they forecast exhaustion sooner than a ticket would be handled, such as a disk set to fill within hours.
- Measure close to the user, at the load balancer or a client probe, not only inside the service: a process that cannot accept connections reports no errors of its own.
- Every page is actionable and urgent and carries an owner, a summary of what is affected, and links to its runbook and dashboard. A response that is always the same mechanical step should be automated, not paged.

## 2. SLIs and targets

- Express an SLI as good events over valid events in a window, for example requests answered without a server error and under a latency threshold, over all valid requests. Decide what is valid: drop health checks; client errors usually do not count, but throttling responses your own service returns usually should.
- Measure latency as the share of requests faster than a threshold, or a high percentile; never as an average, which hides the slow tail.
- Set the target below 100%, from what users need and recent history. The error budget is one minus the target over a rolling window, usually 28 or 30 days: 99.9% over 30 days allows about 43 minutes of full outage.
- Check the query: numerator and denominator come from the same source and labels; each `rate()` range spans several scrape intervals (four is a common floor); and zero traffic gives no result or NaN, which compares as false and is neither a breach nor proof of health.

## 3. Burn-rate alerts

- Burn rate is the observed error ratio divided by the budget ratio (one minus the target). At burn 1 the budget lasts exactly the window; at burn 10 it is gone in a tenth of it.
- Alert on burn rate over two windows joined with `and`: a long window shows the burn is significant, and a short one, about a twelfth of the long, lets the alert clear soon after recovery. Common starting points for a 30-day budget are a page at burn 14.4 over one hour (2% of the budget) and at 6 over six hours (5%), and a ticket at 1 over three days (10%).
- A plain error-ratio threshold over one short window either pages on harmless blips or reacts late to a slow, steady burn.
- With little traffic a single failure is a large ratio: require a minimum number of events, use longer windows or synthetic probes, or combine small services.
- After a target changes, check that every rule built on it was updated.

## 4. Thresholds, durations and flapping

- Each threshold should trace to user impact or the SLO, not to a value nobody remembers choosing.
- `for` (Prometheus) or the pending period (Grafana) requires the condition to hold that long; one evaluation below the threshold resets it, so on a jumpy series a long `for` fires late or never, and a short one pages on spikes.
- For flapping, read the alert's history (fires and resolves per day). Prefer moving to a burn-rate alert, or `keep_firing_for` to hold an alert briefly after it clears; smoothing over a longer range also delays detection, so it is a weakening under section 8.
- Aggregate to the level someone acts on (`sum by (service)`) rather than one alert per pod or instance.

## 5. When the data is missing

- An expression over series that no longer exist returns nothing, and nothing fires: a dead exporter, a renamed metric or label, a relabelling change or a crashed service all look healthy. Pair each critical alert with a check that its data exists (`absent()` or `absent_over_time()`, `up == 0`), or set the no-data and error states explicitly in Grafana.
- Decide whether traffic dropping to zero is itself a problem, and alert on it separately if so.
- Unit tests (`promtool test rules`) catch a rule edited into one that no longer fires, but they feed it series written in the test file, so a metric renamed at its source shows only against live data, as above.

## 6. Labels and cardinality

- Alert and recording rules that keep labels such as user id, raw path, pod name or full URL create many series and many alerts; aggregate those labels away.
- In metrics, unbounded label values (ids, email addresses, raw paths, error text) multiply series, and histograms multiply again by bucket count. Compare the top metrics and labels by series count before and after a change; the TSDB status endpoint (`/api/v1/status/tsdb`) gives them without a query over every series, which on a large server is slow and adds load.
- Dropping a metric or label through relabelling to save cost can silently break alerts and dashboards: search the rules first, and treat the drop as weakening a control.

## 7. Routing, escalation and silences

- Each alert reaches its owning team through a label such as `team` or `service`, and severity decides page or ticket. The default route catches anything unmatched and goes somewhere watched. Test routes before relying on them.
- `group_by`, `group_wait`, `group_interval` and `repeat_interval` set how alerts are batched and re-sent: grouping too broadly hides separate problems, too narrowly floods the receiver. Inhibition mutes downstream alerts while an upstream one fires; require equal labels (cluster, environment) so it never mutes across them.
- Escalation moves an unacknowledged page to the next responder within minutes, so one missed phone does not become a missed incident. Schedules have no gaps, since a page with nobody on call reaches no one, and contact points are tested, since a broken integration stays silent until it is needed.
- A silence has narrow matchers, an end time and a comment with the reason and a ticket. A regex matching everything, or one with no end in sight, mutes every future incident. During an incident, check active silences: one may be why nothing paged.
- Watch the load: a few pages per shift at most, and most of them actionable. An alert nobody acts on is a candidate to change, with evidence.

## 8. Changes that weaken an alert

Raising a threshold, lengthening `for` or widening a query's range, lowering severity, silencing, disabling or deleting an alert, or dropping the metric it reads can hide the next real incident. Each needs evidence (alert history shows non-actionable pages, and the SLI shows no user impact while they fired), the narrowest form (a scoped silence with an end time before a deletion), something that still catches the harm (a burn-rate alert replacing a raw threshold), and approval from the alert's owner, or during an incident from the incident lead, stated in the same step. Use `infra-change-safety` alongside, and `postmortem-and-runbook` when a missed page needs an incident review.

## Read-only commands

```
promtool check rules rules.yml
promtool test rules tests.yml
amtool check-config alertmanager.yml
amtool config routes test --config.file=alertmanager.yml team=app severity=critical
amtool silence query --alertmanager.url=<alertmanager>
curl -s <prometheus>/api/v1/status/tsdb
```

## Answer shape

Decision first: approve, change before merge, or not yet (with the check that decides it). Then the evidence, quoting the rule, route or silence lines and any alert history. Then numbered changes, each with its owner's approval where it weakens or removes an alert.
