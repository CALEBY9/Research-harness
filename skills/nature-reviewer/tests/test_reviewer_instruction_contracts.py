from pathlib import Path


ROOT = Path(__file__).parents[1]


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_severity_and_blocking_contract_is_present() -> None:
    router = read("SKILL.md")
    multi = read("references/multi-review.md")

    assert "Major Concerns" in router and "Major Concerns" in multi
    assert "Minor Comments" in router and "Minor Comments" in multi
    assert "Blocking Yes" in multi
    assert "Minor" in router and "blocking" in router
    assert "Do not impose a concern quota" in multi


def test_reviewers_are_isolated_before_synthesis() -> None:
    router = read("SKILL.md")
    multi = read("references/multi-review.md")

    assert "Separate contexts are needed to" in router
    assert "genuinely separate context" in multi
    assert "Freeze each individual report before comparing" in multi
    assert "not shown to reviewers" in multi
    assert "Never provide another review" in multi


def test_traceability_and_non_invention_are_required() -> None:
    router = read("SKILL.md")
    multi = read("references/multi-review.md")

    assert "claim_pointer" in multi
    assert "evidence_pointer" in multi
    assert "do not invent reviewer identities" in router
