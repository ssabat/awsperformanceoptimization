# AWS Performance Optimizer

A purpose-built performance engineering agent that finds measurable bottlenecks, proposes targeted fixes, and maps recommendations to the AWS Well-Architected Framework.

## Overview

The `performance-optimizer` agent combines application profiling, production telemetry, database and cache optimization, concurrency analysis, and an AWS Well-Architected precheck for the Performance Efficiency pillar. It starts from an explicit KPI baseline, verifies the most important bottleneck, and reports before-and-after results with cost, utilization, and trade-off considerations.

This repository provides the agent prompt in [`performance-optimizer.md`](./performance-optimizer.md), along with assessment reports documenting its review against the AWS Well-Architected Framework. The agent definition is suitable for Claude agent workflows and tools that support Markdown-based custom agent definitions.

## Key Capabilities

- Establishes workload-specific KPIs, baselines, warning thresholds, and critical thresholds
- Profiles application code and database access patterns before recommending changes
- Identifies algorithmic, I/O, query, caching, and concurrency bottlenecks
- Produces parameterized SQL and bounded concurrency examples
- Reviews AWS compute, data, network, monitoring, cost, and sustainability signals
- Maps findings to verified AWS Well-Architected Framework best-practice IDs
- Separates confirmed root causes from hypotheses and requires evidence
- Reports performance, cost, utilization, and trade-offs for every recommendation

## AWS Precheck

The agent can perform a lightweight, read-only AWS precheck across:

| Area | Typical checks |
| --- | --- |
| Requirements | KPI baselines, targets, thresholds, and trade-offs |
| Compute | Instance or workload sizing, Lambda memory, and Graviton considerations |
| Scaling | Load-based auto scaling and capacity behavior |
| Data | Purpose-built storage, replicas, caching, and data-access patterns |
| Network | Connection reuse, batching, compression, locality, and CDN usage |
| Monitoring | Actionable alarms and proportionate, verifiable remediation |
| Efficiency | Latency, cost per request, utilization, and sustainability |

The precheck is intentionally not a full architecture review. Architecture-level changes are handed off to the AWS Well-Architected Review skill for the Performance Efficiency pillar.

## Getting Started

### Requirements

- A tool or agent runtime that accepts Markdown custom-agent definitions
- AWS credentials are optional; they are required only for read-only CloudWatch, X-Ray, Compute Optimizer, Trusted Advisor, or related AWS checks
- Appropriate permissions for the data or systems being profiled

### Installation

Copy `performance-optimizer.md` into the custom-agent directory used by your agent runtime. For Claude Code, place it in:

```text
.claude/agents/performance-optimizer.md
```

Then restart or reload the agent runtime so it discovers the new agent.

For project-local use, copy the file into a `.claude/agents/` directory in your project:

```bash
mkdir -p .claude/agents
cp performance-optimizer.md .claude/agents/performance-optimizer.md
```

## Usage

Invoke the agent when a workload is experiencing a performance regression, when you are preparing for a scaling event, or when you need a data-driven optimization review.

Example requests:

```text
Profile this API and find the highest-impact bottleneck. Start by defining
p95/p99 latency, error-rate, and cost-per-request KPIs.
```

```text
Review this PostgreSQL query and its surrounding data-access pattern. Do not
change the schema or application until you have identified the measured cause.
```

```text
Run a read-only AWS performance precheck for this account and prioritize
findings that affect latency, cost, and utilization.
```

The agent follows this workflow:

1. Define workload-specific KPIs and targets.
2. Collect a baseline and realistic production or load-test telemetry.
3. Profile code, queries, infrastructure, and network behavior.
4. Confirm the biggest bottleneck and state any remaining uncertainties.
5. Implement a focused fix or provide a precise implementation plan.
6. Validate the result under representative load.
7. Report before-and-after metrics and trade-offs.

## Output

Recommendations are structured as an evidence-based table:

| Field | Description |
| --- | --- |
| Bottleneck | The measured or inferred limiting component |
| Root cause | Confirmed with evidence or marked as a hypothesis |
| Fix | The smallest change that addresses the root cause |
| KPI impact | Before-and-after measurements |
| Cost and utilization | Expected resource or spend impact |
| Trade-offs | Performance, cost, security, correctness, or freshness considerations |
| WA ID | Matching AWS Well-Architected best-practice identifier |

## Safety and Boundaries

- AWS write operations are not performed. The precheck uses read-only `describe`, `get`, and `list` operations.
- SQL examples use parameterized statements.
- Cache, pool, queue, and task concurrency limits must be bounded.
- Security controls such as TLS, cryptography, and authentication are not weakened to improve performance.
- Recommendations require profiling or telemetry evidence rather than speculative optimization.
- Well-Architected IDs are included only when they have been checked against the framework.

## Repository Contents

- [`performance-optimizer.md`](./performance-optimizer.md) — Agent prompt and operating contract
- [`performance-optimizer-wa-report.md`](./performance-optimizer-wa-report.md) — Initial gap analysis against the Performance Efficiency pillar
- [`performance-optimizer-overall-summary.md`](./performance-optimizer-overall-summary.md) — Summary of the review process, findings, and follow-up
- `aws-well-architected-review-report.md` — A separate detailed review report; not linked here because it carries a confidential distribution notice
- [`LICENSE`](./LICENSE) — MIT license

These reports document static reviews of the agent prompt. They are not assessments of a deployed workload or AWS account, and earlier findings may describe the prompt before subsequent updates.

## Contributing

Contributions are welcome. Keep changes evidence-based and aligned with the agent's core workflow:

1. Preserve KPI-first analysis and before-and-after reporting.
2. Do not add unsafe or unbounded examples.
3. Verify AWS Well-Architected references against the current framework.
4. Keep architecture redesigns separate from the lightweight precheck.
5. Test prompt changes against a representative performance scenario.

## Testing

The pytest suite statically checks the agent definition for valid YAML frontmatter, required sections and structure, well-formed AWS Well-Architected references, safe code examples, bounded concurrency, read-only AWS CLI commands, and account-ID or credential-like strings.

`uv` installs pytest and PyYAML for this run without requiring a project environment. From the repository root, run:

```bash
uv run --no-project --with pytest --with pyyaml pytest tests/ -v
```

The tests currently read `agents/performance-optimizer.md` and compare it with `.claude/agents/performance-optimizer.md`; both files must exist and match for the suite to pass.

## License

Released under the [MIT License](./LICENSE).
