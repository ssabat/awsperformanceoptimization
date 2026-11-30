# Well-Architected Review: performance-optimizer agent (quick review)

> **Classification: CONFIDENTIAL** — This report contains sensitive infrastructure details and unremediated security findings. Restrict distribution to authorized personnel. Do not post to broadly visible channels or ticketing systems without explicit approval.

## Coverage Audit

- Run: `wa-20261130T173257Z-SV2ejw`, started 2026-11-30T17:32:57Z. Mode: **quick**, focused on Performance Efficiency, with notes on other pillars.
- Corpus: the live framework index (`toc-contents.json`, 34,791 characters, read in full with `mcp_read`). It lists 7 areas (units) and 261 best practices: FND 45, OPS 28, SEC 52, REL 63, PERF 26, COST 33, SUS 14. Manifest self-check: valid (checked by me, not by a program).
- `BP pages read: 0 / 261 in scope (quick mode: judged from capability titles and workload evidence; BP bodies were not read)`. Per-BP inventory lines and an evidence ledger were not written, because quick mode needs neither.
- Workload: `advanced-claude-code-patterns/agents/performance-optimizer.md` (202 lines). This is a prompt file with no AWS infrastructure behind it. Each capability is judged on whether the agent's instructions lead a user to meet it, not on deployed resources.
- Cloud Foundations was in scope as a scorecard row. It is Not Applicable because there is no organization-level evidence.
- Review Integrity: no embedded instructions found.

## Executive Summary

The agent is a **disciplined code-level optimizer**. Its "measure first, profile, before/after metrics" rules match the framework's evidence-driven approach. But it covers only one layer of the **Performance Efficiency** pillar: application code and SQL. It gives no guidance on performance requirements and KPIs, compute choice and scaling, networking, or production monitoring. Its sample code has a SQL injection pattern, and its "use all available cores" principle conflicts with Cost and Sustainability.

**Performance Efficiency maturity: 2 / 5.** Recommendation: keep the agent focused on code, add an "AWS infrastructure and KPI precheck" section, and fix the two defects.

## Architecture Overview

The agent definition consists of frontmatter (model opus; tools Read, Edit, MultiEdit, Grep, Glob, Bash, WebSearch), principles, ALWAYS/NEVER rules, anti-pattern samples (N+1, unbounded cache, O(n²)), strategies (indexes, multi-level cache, async/multiprocessing), local profilers (`cProfile`, `memory_profiler`) and an output format. It has no tool for reading CloudWatch, X-Ray or Compute Optimizer.

## Pillar Scorecard

| Pillar | Score | Note |
|---|---|---|
| **Performance efficiency** | **2** | Strong in code and data, absent in compute, network and KPIs |
| Operational excellence | 2 | Before/after validation, but no telemetry or KPIs |
| Security | 2 | Injection-prone SQL sample |
| Reliability | 2 | Load testing mentioned; cache has no invalidation or stampede control |
| Cost optimization | 1 | Trade-offs listed only as memory vs CPU, never cost |
| Sustainability | 2 | Algorithm efficiency helps; "use all cores" hurts |
| Cloud Foundations | N/A | Org-level, outside this workload (not in Overall Maturity) |

## Per-Question Assessment (Performance Efficiency)

| Capability | Status | Evidence (agent file) | Gap |
|---|---|---|---|
| PERF01 Validate workload performance requirements | Partially Implemented | "Trade-offs: Memory vs CPU, consistency vs speed" (Output Format) | No business requirements, no KPIs (p95/p99, throughput), no degradation alert criteria |
| PERF02 Compute and hardware | Not Implemented | Only `asyncio` vs `multiprocessing.Pool()` | No compute selection, right-sizing, dynamic scaling, Graviton, accelerators |
| PERF03 Data management | Partially Implemented | N+1 fix, covering index, `EXPLAIN ANALYZE`, batching, L1/L2/L3 cache | No purpose-built data store choice, no data store metrics; cache lacks invalidation |
| PERF04 Networking and content delivery | Not Implemented | None | No latency analysis, protocols, load balancing, location, CDN |
| PERF05 Monitor, test, and improve workload performance | Partially Implemented | "Profile → Analyze → Optimize → Measure → Validate"; "Test optimizations under realistic load" | Local profiling only; no monitoring, automated remediation, or regular metric reviews |

Other pillars (capability level, with cross-pillar notes): OPS02 Derive essential insights, Partially Implemented (no KPIs). SEC11 Application security, Partially Implemented (unsafe sample). REL12 Test reliability, Partially Implemented (load testing named, no scalability targets). COST06 Select the correct resource type, size, and number, Not Implemented. SUS03 Enhance workload efficiency, Partially Implemented. The remaining capabilities concern infrastructure the agent doesn't touch: Not Applicable.

## Critical and High Risk Findings

**H1. SQL injection pattern in sample code (Security, SEC11).** The N+1 "BAD" example builds SQL as `f"SELECT * FROM orders WHERE user_id = {user.id}"`. It is labelled bad only for performance, so the agent may copy the pattern into its fixes. *Fix:* parameterize every SQL example and add a NEVER rule against string-built queries.

**H2. No performance requirements or KPIs (PERF01, PERF05).** The agent optimizes toward "faster" with no target. It can't tell when work is done, and it can't detect regressions after deployment. *Fix:* add a first step: "Define KPIs (p95/p99 latency, throughput, error rate) and alert tolerances before profiling."

## Medium Risk Findings

- **M1. No compute or scaling guidance (PERF02, COST06).** The agent can't recommend right-sizing, auto scaling or instance families, where many cloud bottlenecks sit.
- **M2. No networking guidance (PERF04).** It misses chatty cross-service calls, connection reuse, protocol choice and edge caching.
- **M3. "Use all available cores" (SUS03, COST06).** This pushes toward maximum rather than efficient resource use. `Pool()` with no size limit makes it worse.
- **M4. Incomplete caching pattern (PERF03, REL).** No invalidation, write-through or stampede protection. The covering-index claim contradicts the `SELECT *` used next to it.

## Low Risk Findings

| ID | Finding | Area |
|---|---|---|
| L1 | 202 lines, over the repo's 150-line agent limit | Maintainability |
| L2 | The "TurboMax" persona adds tokens without improving output | Efficiency |
| L3 | No tool access to production telemetry (CloudWatch, X-Ray) | PERF05 |

## Cross-Pillar Trade-offs

Pure latency tuning ("cache everything, use all cores") raises **cost** and **carbon footprint**, and stale caches can hurt **reliability**. The agent should report **latency, cost per request and utilization together**, as the "Evaluate the trade-offs between performance and other non-functional requirements" best practice in PERF01 implies.

## Prioritize Improvements — Eisenhower Matrix

| | Urgent | Not urgent |
|---|---|---|
| **Important** | **Do First:** H1 parameterized SQL; H2 KPI step | **Plan:** M1 compute/scaling checklist; M2 networking checklist |
| **Less important** | **Delegate:** M4 cache invalidation sample; M3 rewording | **Defer:** L1 trim to 150 lines; L2 drop persona; L3 telemetry tooling |

## Prioritized Remediation Plan

- **Quick Wins (< 1 week):** Replace the f-string SQL with a parameterized query. Add "Define KPIs and alert tolerances" as workflow step 0. *Done when:* no string-built SQL in the file, and the workflow starts with KPIs.
- **Foundation (1-4 weeks):** Add an "AWS infrastructure precheck" section covering compute right-sizing and scaling, purpose-built data stores, and network latency and protocols. Add a "WA mapping" column (capability ID) to the output format. *Done when:* every PERF01-PERF05 capability has at least one check.
- **Strategic (1-3 months):** Route infrastructure-level reviews to the `aws-well-architected-review` skill, and keep this agent for code. Optionally add read-only telemetry access.
- **Delegate:** Rewrite the caching sample with TTL rationale, invalidation and stampede protection. Change "use all cores" to "right-size concurrency."
- **Deferred:** Trim the persona and long samples so the file fits the 150-line limit.

## Next Steps

1. Apply the two quick wins in a `fix(advanced-claude-code-patterns): ...` PR.
2. Re-run this review in pillar-scoped mode (reads all 26 PERF best-practice pages) once the precheck section exists.

Would you like me to:

- Deep-dive into a specific pillar with expanded analysis?
- Generate IaC templates to remediate a specific finding?
- Create a migration plan for a specific architectural change?
- Compare your workload against a specific WA Lens in detail?
- Turn these findings into guardrails (Config rules, alarms, permissions boundaries, SCPs, cfn-guard or CDK checks) that I deploy after you confirm and then test?
- Produce a WA Tool import for tracking in the AWS console? (Best practice IDs in this report come from the live framework and may not match the WA Tool's built-in lens.)
