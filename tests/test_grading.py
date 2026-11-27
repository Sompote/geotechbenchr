from geotechbench.grading import grade, majority, mcnemar, parse_answers, same_answer, wilson

ITEM = {"answers": [{"name": "q", "unit": "kPa", "value": 100.0, "tolerance_pct": 2.0},
                    {"name": "v", "unit": "", "value": "adequate", "tolerance_pct": 0.0, "kind": "verdict"}]}


def test_parse_last_json_block_and_think_tags():
    text = "<think>```json\n{\"answers\": {\"q\": 1}}\n```</think> work\n```json\n{\"answers\": {\"q\": 101, \"v\": \"Adequate\"}}\n```"
    assert parse_answers(text) == {"q": 101, "v": "Adequate"}
    assert parse_answers("no block") is None


def test_grade_tolerance_and_verdict():
    assert grade(ITEM, {"q": 101.9, "v": "adequate"})[0]
    assert not grade(ITEM, {"q": 102.1, "v": "adequate"})[0]           # outside 2 %
    assert not grade(ITEM, {"q": 100, "v": "not adequate"})[0]
    assert grade(ITEM, {"q": "100 kPa", "v": " Adequate "})[0]         # unit text and case tolerated
    assert not grade(ITEM, None)[0]


def test_majority_and_agreement():
    sets = [{"q": 100.0, "v": "adequate"}, {"q": 100.4, "v": "adequate"}, {"q": 150, "v": "adequate"}, None]
    best, votes = majority(sets)
    assert votes == 2 and best["q"] in (100.0, 100.4)
    assert same_answer({"q": 100}, {"q": 100.9}) and not same_answer({"q": 100}, {"q": 102})


def test_stats():
    lo, hi = wilson(50, 100)
    assert 40 < lo < 50 < hi < 60
    assert mcnemar(0, 0) == 1.0 and round(mcnemar(31, 25), 3) == 0.504
