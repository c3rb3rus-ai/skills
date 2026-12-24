"""Tests for ci/identity_guard.py, the commit identity and real-name guard.

Deny paths first. All names and emails here are
made up; the real deny terms only ever exist in a GitHub Actions secret.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ci"))

import identity_guard as g  # noqa: E402

OK_EMAIL = "333969096+c3rb3rus-ai@users.noreply.github.com"


def commit(**over):
    base = {
        "sha": "abc1234",
        "author_name": "c3rb3rus-ai",
        "author_email": OK_EMAIL,
        "committer_name": "c3rb3rus-ai",
        "committer_email": OK_EMAIL,
        "message": "Add a thing",
    }
    base.update(over)
    return base


# --- deny paths -------------------------------------------------------------

@pytest.mark.parametrize("field,value", [
    ("author_name", "Jane Q Example"),
    ("author_email", "jane.example@gmail.com"),
    ("committer_name", "Jane Q Example"),
    ("committer_email", "jane@example.com"),
    ("author_email", "noreply@github.com"),          # GitHub only allowed as committer
    ("author_email", "123+someoneelse@users.noreply.github.com"),
])
def test_unapproved_identity_is_refused(field, value):
    problems = g.check_identities([commit(**{field: value})])
    assert problems and "abc1234" in problems[0]


def test_problem_report_never_echoes_the_bad_value():
    problems = g.check_identities([commit(author_name="Jane Q Example")])
    assert "Jane" not in " ".join(problems)


def test_deny_term_in_commit_message_is_refused():
    problems = g.check_content([commit(message="Fix by Jane Example")], [], ["jane example"])
    assert problems


def test_deny_term_in_added_line_is_refused_case_insensitively():
    added = [("README.md", 3, "Written by JANE EXAMPLE")]
    problems = g.check_content([], added, ["Jane Example"])
    assert problems == ["README.md:3 contains a denied term"]


def test_deny_term_report_never_echoes_the_term_or_line():
    added = [("notes.md", 1, "contact jane@example.com")]
    problems = g.check_content([], added, ["jane@example.com"])
    assert "jane" not in " ".join(problems).lower()


def test_missing_deny_terms_fails_closed():
    with pytest.raises(g.GuardError):
        g.parse_terms("")
    with pytest.raises(g.GuardError):
        g.parse_terms(None)


def test_blank_and_tiny_terms_are_rejected_so_they_cannot_match_everything():
    with pytest.raises(g.GuardError):
        g.parse_terms("\n , \n")
    with pytest.raises(g.GuardError):
        g.parse_terms("ab")


# --- allow paths ------------------------------------------------------------

def test_approved_identity_passes():
    assert g.check_identities([commit()]) == []


def test_github_web_merge_committer_passes():
    c = commit(author_name="c3rb3rus", committer_name="GitHub", committer_email="noreply@github.com")
    assert g.check_identities([c]) == []


def test_clean_content_passes():
    added = [("README.md", 1, "c3rb3rus skills are plain Markdown")]
    assert g.check_content([commit()], added, ["jane example"]) == []


def test_terms_parse_from_newlines_and_commas():
    assert g.parse_terms("Jane Example\njane@example.com, J. Example") == [
        "jane example", "jane@example.com", "j. example"]


def test_added_lines_parser_reads_unified_diff():
    diff = (
        "diff --git a/x.txt b/x.txt\n"
        "--- a/x.txt\n"
        "+++ b/x.txt\n"
        "@@ -1,2 +1,3 @@\n"
        " keep\n"
        "-old\n"
        "+new line\n"
        "+another\n"
    )
    assert g.added_lines(diff) == [("x.txt", 2, "new line"), ("x.txt", 3, "another")]
