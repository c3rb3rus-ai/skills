"""Checks on the skill files: frontmatter, licence and no personal details."""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SKILLS = sorted(p for p in (REPO / "skills").iterdir() if p.is_dir())

# Generic patterns only. Personal terms (names, emails, hostnames) are never
# listed in this public repo: the identity-guard workflow reads them from the
# JSAI_DENY_TERMS Actions secret and checks every commit and added line.
PRIVATE_DETAIL = re.compile(
    r"home\.arpa"
    r"|\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"
    r"|\b192\.168\.\d{1,3}\.\d{1,3}\b"
    r"|\b172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b"
)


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
    for path in skill.rglob("*"):
        if path.is_file():
            assert not PRIVATE_DETAIL.search(path.read_text().lower()), path.name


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


@pytest.mark.parametrize("sample", [
    "see router.home.arpa", "host 10.0.0.5", "ip 192.168.1.20", "gw 172.20.0.1",
])
def test_private_detail_pattern_catches_lab_details(sample):
    assert PRIVATE_DETAIL.search(sample)


@pytest.mark.parametrize("sample", ["version 1.10.2", "172.32.0.1", "example.com"])
def test_private_detail_pattern_allows_ordinary_text(sample):
    assert not PRIVATE_DETAIL.search(sample)
