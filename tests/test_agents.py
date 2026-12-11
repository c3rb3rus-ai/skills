"""Checks on the agent files: least privilege is a test, not a promise."""

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
AGENTS = REPO / "agents"
READ_ONLY = {"Read", "Grep", "Glob"}


def front(name):
    text = (AGENTS / f"{name}.md").read_text()
    assert text.startswith("---\n"), name
    return text.split("---")[1]


def tools(name):
    line = next(l for l in front(name).splitlines() if l.startswith("tools:"))
    return {t.strip() for t in line.split(":", 1)[1].split(",")}


def test_expected_agents_exist():
    names = {p.stem for p in AGENTS.glob("*.md")}
    assert names == {"reviewer", "security-reviewer", "spec-checker", "test-writer"}


@pytest.mark.parametrize("name", ["reviewer", "security-reviewer", "spec-checker"])
def test_review_agents_are_read_only(name):
    assert tools(name) == READ_ONLY


def test_every_agent_has_explicit_tools_and_no_agent_tool():
    # An agent without a tools line inherits every tool, including Bash.
    for path in AGENTS.glob("*.md"):
        assert "Agent" not in tools(path.stem), path.name


def test_every_agent_has_name_matching_file_and_description():
    for path in AGENTS.glob("*.md"):
        fm = front(path.stem)
        assert f"name: {path.stem}\n" in fm, path.name
        assert "\ndescription: " in fm, path.name


def test_test_writer_wires_guard_fail_closed():
    fm = front("test-writer")
    assert tools("test-writer") == {"Read", "Grep", "Glob", "Edit", "Write", "Bash"}
    assert 'matcher: "Edit|Write|Bash"' in fm
    assert "test_writer_guard.py" in fm
    assert 'onFailure: "block"' in fm


def test_no_personal_details():
    banned = ["jarrod", "richardson", "home.arpa", "192.168.", "jsai-"]
    for path in list(AGENTS.glob("*.md")) + [REPO / "hooks" / "test_writer_guard.py", REPO / "install.py"]:
        text = path.read_text().lower()
        for word in banned:
            assert word not in text, (path.name, word)
