# Performance Optimizer Agent: Well-Architected Gap Analysis

**Subject:** `advanced-claude-code-patterns/agents/performance-optimizer.md` (202 lines, model: opus)
**Benchmark:** AWS Well-Architected Framework, Performance Efficiency pillar (PERF01-PERF05), plus cross-pillar impacts
**Date:** 2026-11-30

---

## 1. Executive Summary

The agent is a solid **code-level** optimizer: its "measure first, profile, before/after metrics" discipline matches the pillar's spirit and PERF05 (process and culture). However, it has **no cloud or architecture awareness**. Of the five Performance Efficiency questions, it fully covers none, partially covers three, and misses two. It also contains one security defect in sample code and principles that conflict with the Cost and Sustainability pillars.

**Overall rating: Partial (about 35% alignment).**

---

## 2. Pillar Scorecard

| WA Question | What the agent checks | Rating |
|---|---|---|
| **PERF01** Select resources and architecture patterns | Algorithmic Big-O only. No architecture patterns, no managed/serverless options, no use of data to choose patterns | Gap |
| **PERF02** Select and use compute | Async vs multiprocessing only. No instance type/family, Graviton, Lambda memory sizing, auto scaling, or Compute Optimizer | Gap |
| **PERF03** Store, manage, access data | N+1, indexes, EXPLAIN, batching, multi-level cache. No purpose-built DB selection, storage tiering, or read replicas | Partial |
| **PERF04** Networking and content delivery | Nothing on latency, CDN, edge, placement, or connection reuse | Missing |
| **PERF05** Process and culture | Strong: profile, measure, validate, before/after metrics, load testing. Missing KPIs, continuous monitoring, alarms | Partial (strong) |

### Design principles check

| Principle | Status |
|---|---|
| Democratize advanced technologies (use managed services) | Not addressed |
| Go global in minutes | Not addressed |
| Use serverless architectures | Not addressed |
| Experiment more often | Partially (measure/validate loop) |
| Consider mechanical sympathy | Partially (Big-O, CPU vs I/O bound) |

---

## 3. Key Findings

### F1. Code-only scope; no infrastructure lens (High)
All checks are application-level Python/SQL. The agent cannot recommend right-sizing, scaling policies, caching services (ElastiCache, DAX), CDN (CloudFront), or purpose-built databases, which is where most cloud performance wins sit. Its tools (Read/Grep/Bash) also give it no way to read CloudWatch, X-Ray, or Compute Optimizer data.

### F2. No production telemetry or KPIs (High, PERF05)
Profiling is local only (`cProfile`, `memory_profiler`). There is no mention of defining KPIs (p95/p99 latency, throughput), distributed tracing, synthetic canaries, or alarms on regression. "Profile Continuously" is stated as a principle but has no mechanism.

### F3. SQL injection in sample code (High, Security pillar)
The N+1 "BAD" example builds SQL with an f-string (`f"... user_id = {user.id}"`). It is labeled bad for performance, not for injection, so an LLM may copy the pattern. Use parameterized queries in every example.

### F4. Principles conflict with Cost and Sustainability (Medium)
- "Parallelize Wisely: Use all available cores" and `Pool()` with default size push toward maximum resource use, not efficient use.
- No trade-off between performance and cost (for example, larger instance vs better algorithm). The Sustainability pillar asks to maximize utilization and minimize resources per unit of work.

### F5. Caching guidance is incomplete (Medium, PERF03 / Reliability)
The multi-level cache example has no invalidation or write-through strategy, no stampede protection, and no handling of stale reads. The "covering index" comment is only true when the query reads just `email` and `name`, yet the next example uses `SELECT *`.

### F6. No networking checks (Medium, PERF04)
No checks for chatty cross-service calls, missing connection pooling / keep-alive, payload compression, cross-AZ or cross-Region latency, or edge caching.

### F7. Repo standard deviation (Low)
The repo's CLAUDE.md caps agents at 150 lines; this file is 202. The "TurboMax" persona adds tokens without improving output.

---

## 4. Prioritized Recommendations

| # | Action | Pillar | Effort |
|---|---|---|---|
| 1 | Parameterize all SQL in examples | Security | Low |
| 2 | Add an **"AWS / infrastructure checks"** section: right-sizing (Compute Optimizer), Graviton, Lambda memory tuning, auto scaling, ElastiCache/DAX, read replicas, CloudFront | PERF01-04 | Medium |
| 3 | Add **KPI and telemetry** step to the workflow: define p95/p99 targets, read CloudWatch / X-Ray, set regression alarms | PERF05, OPS | Medium |
| 4 | Replace "use all available cores" with "right-size concurrency; report cost per request alongside latency" | Cost, Sustainability | Low |
| 5 | Add cache invalidation, TTL rationale, and stampede protection to caching guidance | PERF03, REL | Low |
| 6 | Add a networking checklist: connection reuse, batching across services, compression, data locality | PERF04 | Low |
| 7 | Extend output format with a **WA mapping** column (BP ID per finding) and cost impact | All | Low |
| 8 | Trim persona and examples to get under 150 lines; move long samples to a reference file | Repo standard | Low |

**Suggested workflow update:**
`Define KPIs -> Measure (prod telemetry + profiler) -> Analyze (code, data, compute, network) -> Optimize -> Validate under load -> Report latency + cost + utilization`

---

## 5. Conclusion

The agent is a good **inner-loop code optimizer** and should stay focused, but it should not be presented as a Well-Architected performance reviewer. Two options:

1. **Extend it** with recommendations 1-7 (estimated +40 lines after trimming), or
2. **Keep it code-focused**, fix F3/F4, and route infrastructure-level performance reviews to the `aws-well-architected-review` skill (pillar-scoped to Performance Efficiency).

Option 2 is recommended: it keeps the agent small and avoids duplicating a maintained WA review capability.

---
*Method: static review of the agent definition against the Performance Efficiency pillar questions and design principles. No workload or AWS account was assessed.*
