"""Checks on the skill files: frontmatter, licence and no personal details."""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SKILLS = sorted(p for p in (REPO / "skills").iterdir() if p.is_dir())


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_skill_frontmatter(skill):
    text = (skill / "SKILL.md").read_text()
    assert text.startswith("---\n"), skill.name
    fm = text.split("---")[1]
    assert f'name: "{skill.name}"' in fm
    desc = re.search(r'description: "(.*)"', fm)
    assert desc and 0 < len(desc.group(1)) <= 1024


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_skill_carries_licence(skill):
    assert (skill / "LICENSE").is_file()


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_skill_has_no_personal_details(skill):
    banned = ["jarrod", "richardson", "home.arpa", "192.168.", "jsai-"]
    for path in skill.rglob("*"):
        if path.is_file():
            text = path.read_text().lower()
            for word in banned:
                assert word not in text, (path.name, word)


def test_job_search_keeps_its_guardrails():
    # The hard rules are the point of this skill; dropping one should fail CI.
    text = (REPO / "skills" / "job-search" / "SKILL.md").read_text()
    for phrase in [
        "Nothing leaves without the user's yes",
        "Verify before you invest",
        "Claims come only from the claim pool",
        "No overclaiming",
        "old-versus-new list",
        "In a scheduled run, stop here",
    ]:
        assert phrase in text, phrase
