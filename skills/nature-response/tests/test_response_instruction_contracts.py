from pathlib import Path


ROOT = Path(__file__).parents[1]


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_decision_type_handling_is_present_without_dead_stop() -> None:
    router = read("SKILL.md")
    workflow = read("static/core/workflow.md")

    assert "Major Revision" in router and "Minor Revision" in router
    assert "Pending confirmation" in router
    assert "Pending confirmation" in workflow
    assert "do not dead-stop" in workflow


def test_reviewer_isolation_is_required_in_core_and_qa() -> None:
    stance = read("static/core/stance.md")
    qa = read("references/qa-checklist.md")

    assert "mutually blind by default" in stance
    assert "must not reveal another reviewer's" in stance
    assert "Each reviewer-facing file contains only one reviewer's comments" in qa
    assert "complete standalone answer" in qa


def test_missed_existing_text_is_treated_as_a_clarity_problem() -> None:
    stance = read("static/core/stance.md")
    qa = read("references/qa-checklist.md")

    assert "not sufficiently visible or clear" in stance
    assert 'No response says "we already stated this"' in qa
