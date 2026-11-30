I regenerated advanced-claude-code-patterns/agents/performance-optimizer.md using the Well-Architected Framework read live through aws-mcp, and copied it to .claude/agents/performance-optimizer.md so the two stay identical. It's now 144 lines. A text check found no string-built SQL, unbounded Pool(), "TurboMax" or "use all available cores" left. I haven't run the agent on a real task.

How I checked it against the framework:
- I read the full framework index through aws-mcp (34,791 characters, nothing cut off). All 16 IDs the file cites match it: PERF01–PERF05, COST06-BP02 and SUS03-BP01.
- I read 5 best-practice pages: PERF01-BP03, PERF01-BP04, PERF02-BP03, PERF03-BP05 and PERF05-BP03. Each read stopped before its "Resources" section, but the outcomes, anti-patterns and guidance I used were all covered.

What the pages added beyond the earlier version:

┌─────────────────────┬───────────────────────────────────────────────────────────────────────────────────────────┐
│    Best practice    │                                    Change in the agent                                    │
├─────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────┤
│ PERF01-BP03 KPIs    │ KPIs are chosen by workload type (web, batch, ML), and each has a baseline plus warning   │
│                     │ and critical thresholds. New principle: use percentiles, not averages.                    │
├─────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────┤
│ PERF01-BP04         │ Every recommended alert must lead to a specific action. Static thresholds for stable      │
│ Degradation alerts  │ KPIs, anomaly detection for variable traffic.                                             │
├─────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────┤
│ PERF02-BP03         │ New principle: profile before adding capacity. New rule: never weaken TLS, crypto or auth │
│ Right-sizing        │  to save CPU without a security review. Measure over a window that includes peak load,    │
│                     │ and use Trusted Advisor alongside Compute Optimizer.                                      │
├─────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────┤
│                     │ The cache is treated as an accelerator that can always fall back to the database. Cache   │
│ PERF03-BP05 Caching │ keys depend on the data, not on who is asking. Adds client timeouts and connection        │
│                     │ pooling, and a cache hit rate target of about 80%.                                        │
├─────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────┤
│ PERF05-BP03         │ Root causes are labeled "confirmed" (with evidence) or "hypothesis". Recommended          │
│ Automated           │ automatic fixes must be proportionate and must check that they worked.                    │
│ remediation         │                                                                                           │
└─────────────────────┴───────────────────────────────────────────────────────────────────────────────────────────┘

The earlier fixes are all still there: parameterized SQL, the KPI-first workflow, bounded concurrency, cache invalidation with protection against simultaneous rebuilds, the AWS precheck table, read-only AWS calls, the WA ID column, and no persona.

Nothing is committed. To confirm the gaps are closed, a Performance Efficiency review that reads all 26 PERF best-practice pages is the next step.
