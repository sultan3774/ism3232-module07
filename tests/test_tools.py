import database
from tools import SpokewellTools


def make_tools(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpokewellTools(db_file)


def customer(text):
    return [{"role": "user", "content": text}]


def test_lookup_repair_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    text = "Is repair R200 ready?"
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": text},
        customer(text),
    )
    assert "in repair" in reply


def test_pickup_change_waits(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_pickup_change",
        {"ticket_id": "R200", "new_value": "2026-11-22"},
        customer("Can I pick up R200 on 2026-11-22?"),
    )
    assert "sent to staff" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_repair(tools.db_file, "R200")["pickup_date"] == "2026-11-20"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("unknown", {}, customer("Hello"))
    assert "There is no tool named" in reply


def test_missing_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_repair", {}, customer("Repair status"))
    assert "missing" in reply


def test_made_up_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": "R201"},
        customer("Where is R200?"),
    )
    assert "has not given that ticket ID" in reply


def test_check_part_stock(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "check_part",
        {"item": "brake pads"},
        customer("Do you have brake pads?"),
    )
    assert "0" in reply
    assert "brake pads" in reply
