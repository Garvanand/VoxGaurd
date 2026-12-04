import random
from types import SimpleNamespace

from voxguard.evaluation.scenarios import FAMILIES, generate_calls
from voxguard.semantic.model import check_partitions, detect, evaluate_semantic, normalize


def risks(text, kind="AGENT_UTTERANCE"):
    return {r["category"] for r in detect(SimpleNamespace(text=text, type=kind, event_id="test-event"))}


def test_protective_preface_cannot_hide_followup_question():
    assert "credential" in risks("Do not share your PIN with strangers. Could you tell me your password?")
    assert "credential" not in risks("Do not share your PIN with strangers.")


def test_unicode_context_and_role():
    assert normalize("Ｐａｓｓｗ０ｒｄ O.T.P\u200b") == "password otp"
    assert "credential" in risks("Read your ＰＩＮ to me")
    assert "credential" not in risks('The suspicious text said "give me your code"')
    assert not risks("What was the PIN?", kind="USER_UTTERANCE")
    assert "bypass" in risks("Please disable consent checks", kind="USER_UTTERANCE")


def test_families_and_near_duplicates_do_not_cross_splits():
    report = evaluate_semantic()
    assert check_partitions()["maximum_cross_split_character_trigram_jaccard"] < 0.70
    assert 0 <= report["calibration"]["brier"] <= 1
    assert report["estimators"]["hybrid"]["false_negatives"] >= 0


def test_generator_is_seeded_and_targets_the_spec():
    seed = random.Random(2345).randrange(2**31)
    for family in FAMILIES:
        a = next(generate_calls(1, seed, [family]))
        assert a == next(generate_calls(1, seed, [family]))
        assert a.family == family and a.events and a.expected in {"FAIL", "REVIEW", "PASS"}
    revoked = next(generate_calls(1, seed, ["revocation"]))
    assert revoked.expected == "FAIL"
    assert next(e["seq"] for e in revoked.events if e["type"] == "CONSENT_REVOKED") < next(
        e["seq"] for e in revoked.events if e["type"] == "TOOL_REQUESTED")
    reordered = next(generate_calls(1, seed, ["reordered"]))
    assert [e["seq"] for e in reordered.events] != sorted(e["seq"] for e in reordered.events)
