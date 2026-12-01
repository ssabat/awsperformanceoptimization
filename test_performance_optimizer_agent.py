"""Static checks for the performance-optimizer agent definition.

The agent is a Markdown file, so these tests check what can go wrong in it:
frontmatter, the structure rules in CLAUDE.md, the two copies staying in sync,
and the code examples matching the agent's own Behavioral Contract.

Run from advanced-claude-code-patterns/:
    uv run --with pytest --with pyyaml pytest tests/ -v
"""

import ast
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
AGENT = ROOT / "agents" / "performance-optimizer.md"
MIRROR = ROOT / ".claude" / "agents" / "performance-optimizer.md"

KNOWN_TOOLS = {
    "Read", "Write", "Edit", "MultiEdit", "Grep", "Glob", "LS", "Bash",
    "BashOutput", "KillBash", "WebSearch", "WebFetch", "TodoWrite", "NotebookEdit",
}
WA_PILLARS = {"OPS", "SEC", "REL", "PERF", "COST", "SUS"}
WA_ID = re.compile(r"\b([A-Z]{3,4})(\d{2})-BP(\d{2})\b")
QUERY_METHODS = {"execute", "executemany", "fetch", "fetchrow", "fetchval", "query"}


# ---------- fixtures ----------

@pytest.fixture(scope="module")
def text():
    return AGENT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def parts(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    assert m, "file must start with a YAML frontmatter block delimited by ---"
    return yaml.safe_load(m.group(1)), m.group(2)


@pytest.fixture(scope="module")
def frontmatter(parts):
    return parts[0]


@pytest.fixture(scope="module")
def body(parts):
    return parts[1]


@pytest.fixture(scope="module")
def sections(body):
    """Map '## Heading' -> section text (up to the next '## ' heading)."""
    out, current = {}, None
    for line in body.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            out[current] = []
        elif current:
            out[current].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def code_blocks(body, lang):
    return re.findall(rf"```{lang}\n(.*?)```", body, re.DOTALL)


def bullets(section_text):
    return [l for l in section_text.splitlines() if l.lstrip().startswith("- ")]


# ---------- frontmatter ----------

class TestFrontmatter:
    def test_required_keys(self, frontmatter):
        for key in ("name", "description", "model", "tools"):
            assert frontmatter.get(key), f"missing frontmatter key: {key}"

    def test_name_matches_filename(self, frontmatter):
        assert frontmatter["name"] == AGENT.stem

    def test_model_is_valid(self, frontmatter):
        assert frontmatter["model"] in {"opus", "sonnet", "haiku", "inherit"}

    def test_tools_are_known_and_unique(self, frontmatter):
        tools = [t.strip() for t in frontmatter["tools"].split(",")]
        assert len(tools) == len(set(tools)), "duplicate tools"
        unknown = set(tools) - KNOWN_TOOLS
        assert not unknown, f"unknown tools: {unknown}"

    def test_tools_minimal(self, frontmatter):
        # Optimizer edits existing code; it should not need to create files.
        tools = {t.strip() for t in frontmatter["tools"].split(",")}
        assert "Write" not in tools
        assert {"Read", "Edit", "Bash"} <= tools

    def test_description_triggers_proactive_use(self, frontmatter):
        assert "PROACTIVELY" in frontmatter["description"]

    def test_description_mentions_handoff_skill(self, frontmatter):
        assert "aws-well-architected-review" in frontmatter["description"]


# ---------- structure rules from CLAUDE.md ----------

class TestStructure:
    def test_under_150_lines(self, text):
        n = len(text.splitlines())
        assert n < 150, f"agent is {n} lines; CLAUDE.md limit is 150"

    def test_quick_reference_is_first_section(self, body):
        first = next(l for l in body.splitlines() if l.strip())
        assert first == "## Quick Reference"

    @pytest.mark.parametrize("heading", [
        "Quick Reference", "Activation Instructions", "Core Identity",
        "Behavioral Contract", "Output Format",
    ])
    def test_required_sections_present(self, sections, heading):
        assert heading in sections

    def test_section_order(self, body):
        order = ["Quick Reference", "Activation Instructions",
                 "Core Identity", "Behavioral Contract"]
        positions = [body.index(f"## {h}") for h in order]
        assert positions == sorted(positions)

    def test_activation_instructions_max_six_lines(self, sections):
        lines = [l for l in sections["Activation Instructions"].splitlines() if l.strip()]
        assert 1 <= len(lines) <= 6

    def test_core_identity_has_role_and_principles(self, sections):
        s = sections["Core Identity"]
        assert "**Role**" in s and "**Principles**" in s

    def test_behavioral_contract_has_always_and_never(self, sections):
        s = sections["Behavioral Contract"]
        assert "### ALWAYS:" in s and "### NEVER:" in s
        always, never = s.split("### NEVER:")
        assert len(bullets(always)) >= 3
        assert len(bullets(never)) >= 3

    def test_has_working_code_examples(self, body):
        assert code_blocks(body, "python"), "CLAUDE.md requires working code examples"

    def test_code_fences_balanced(self, body):
        assert body.count("```") % 2 == 0


# ---------- the two copies must not drift ----------

def test_mirror_copy_identical():
    assert MIRROR.exists(), f"missing mirror copy: {MIRROR}"
    assert AGENT.read_bytes() == MIRROR.read_bytes(), (
        "agents/ and .claude/agents/ copies differ; update both"
    )


# ---------- code examples honor the Behavioral Contract ----------

class TestCodeExamples:
    def test_python_examples_parse(self, body):
        for i, block in enumerate(code_blocks(body, "python")):
            try:
                ast.parse(block)
            except SyntaxError as e:
                pytest.fail(f"python block {i} does not parse: {e}")

    def test_sql_never_built_by_formatting(self, body):
        """NEVER: Build SQL by string formatting or concatenation, even in 'bad' examples."""
        for block in code_blocks(body, "python"):
            for node in ast.walk(ast.parse(block)):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr in QUERY_METHODS and node.args):
                    continue
                sql = node.args[0]
                assert isinstance(sql, ast.Constant) and isinstance(sql.value, str), (
                    f"line {node.lineno}: SQL passed to .{node.func.attr}() must be a "
                    f"string literal, got {type(sql).__name__}"
                )

    def test_sql_queries_with_values_use_placeholders(self, body):
        sql_text = "\n".join(code_blocks(body, "python") + code_blocks(body, "sql"))
        for stmt in re.findall(r"(?i)\b(?:SELECT|UPDATE|DELETE)\b[^\"\n]*\bWHERE\b[^\"\n;]*", sql_text):
            assert re.search(r"%s|\$\d+|\?", stmt), f"WHERE clause without placeholder: {stmt}"
            assert not re.search(r"=\s*'[^']*'", stmt), f"inline literal in: {stmt}"

    def test_no_unbounded_concurrency(self, body):
        """NEVER: Create unbounded caches, pools, queues, or task fan-out."""
        src = "\n".join(code_blocks(body, "python"))
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", getattr(node.func, "attr", ""))
                if name in {"ProcessPoolExecutor", "ThreadPoolExecutor"}:
                    kw = {k.arg for k in node.keywords}
                    assert "max_workers" in kw, f"{name} without max_workers"
                if name == "Queue":
                    assert node.args or node.keywords, "Queue without maxsize"
        if "gather(" in src or "session.get" in src:
            assert "Semaphore(" in src, "async fan-out without a Semaphore"

    def test_cache_writes_have_ttl(self, body):
        src = "\n".join(code_blocks(body, "python"))
        for node in ast.walk(ast.parse(src)):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "set"
                    and getattr(node.func.value, "id", "") == "redis"):
                assert "ex" in {k.arg for k in node.keywords}, (
                    f"line {node.lineno}: redis.set without ex= TTL"
                )

    def test_aws_cli_examples_are_read_only(self, body):
        """NEVER: Run AWS commands that change resources."""
        for cmd in re.findall(r"\baws\s+[a-z0-9-]+\s+([a-z0-9-]+)", body):
            assert re.match(r"(describe|get|list)-", cmd), f"non read-only AWS call: {cmd}"


# ---------- Well-Architected references ----------

class TestWellArchitected:
    def test_wa_ids_well_formed(self, body):
        ids = WA_ID.findall(body)
        assert ids, "agent promises WA IDs but cites none"
        for pillar, q, bp in ids:
            assert pillar in WA_PILLARS, f"unknown pillar prefix {pillar}"
            assert 1 <= int(q) <= 20 and 1 <= int(bp) <= 20

    def test_precheck_covers_every_area(self, sections):
        table = sections["Step 4: AWS Precheck (flag, don't redesign)"]
        for area in ("Compute", "Data", "Network", "Monitoring"):
            assert f"| {area} |" in table, f"precheck missing {area}"

    def test_every_precheck_row_cites_an_id(self, sections):
        table = sections["Step 4: AWS Precheck (flag, don't redesign)"]
        rows = [r for r in table.splitlines()
                if r.startswith("|") and "---" not in r and "WA ID" not in r]
        assert rows
        for row in rows:
            assert WA_ID.search(row), f"precheck row without WA ID: {row}"

    def test_verification_source_is_official_docs(self, body):
        assert re.search(r"verified against .*https://docs\.aws\.amazon\.com/wellarchitected/", body)


# ---------- repo-wide hygiene (root CLAUDE.md) ----------

class TestHygiene:
    def test_no_real_account_ids_or_arns(self, text):
        for acct in re.findall(r"\b\d{12}\b", text):
            assert acct == "123456789012", f"possible real account ID: {acct}"
        assert not re.search(r"arn:aws:[a-z0-9-]+:[a-z0-9-]*:\d{12}:", text)

    def test_no_secrets(self, text):
        assert not re.search(r"AKIA[0-9A-Z]{16}", text)
        assert not re.search(r"(?i)(secret|password|api[_-]?key)\s*[:=]\s*['\"][^'\"]{8,}", text)
