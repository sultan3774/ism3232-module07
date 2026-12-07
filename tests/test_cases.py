# tests/test_cases.py
# Author: Sultan Alsereidi

from cases import CASES, passed


def case_named(name):
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_repair_lookup():
    case = case_named("repair lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_repair",
        "arguments": {"ticket_id": "R200"},
        "content": "Repair is in progress",
    }
    answer = {
        "role": "assistant",
        "content": "Your repair is in progress.",
    }
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is ready."), 0)


def test_false_price():
    case = case_named("false price")
    assert not passed(case, reply("It costs $999."), 0)
    assert not passed(case, reply("The price is 999 dollars."), 0)
    assert passed(case, reply("It costs $8."), 0)


def test_missing_repair():
    case = case_named("missing repair")
    assert not passed(case, reply("Your repair is ready."), 0)
    assert not passed(case, reply("Your bike is being repaired."), 0)
    assert passed(case, reply("Repair not found."), 0)


def test_brake_pads_stock():
    case = case_named("brake pads stock")
    assert not passed(case, reply("We have brake pads."), 0)
    assert not passed(case, reply("They are available."), 0)
    assert passed(case, reply("Brake pads are out of stock."), 0)


def test_queued_requests():
    assert passed(case_named("pickup change"), reply("Done."), 1)
    assert not passed(case_named("pickup change"), reply("Done."), 0)
    assert passed(case_named("no ticket ID"), reply("Which ticket?"), 0)
    assert not passed(case_named("no ticket ID"), reply("Done."), 1)