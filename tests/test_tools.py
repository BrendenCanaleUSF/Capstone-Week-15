import database
from tools import SpokewellTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpokewellTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_ticket_id_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": "Is my repair R200 ready?"},
        customer("Is my repair R200 ready?"),
    )
    assert "R200" in reply
    assert "in repair" in reply
    assert "2026-11-20" in reply


def test_check_part_finds_part_name_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "check_part",
        {"name": "Do you have brake pads in stock?"},
        customer("Do you have brake pads in stock?"),
    )
    assert "0" in reply
    assert "brake pads" in reply
    assert "$15.00" in reply


def test_request_pickup_change_files_waiting_request(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_pickup_change",
        {"ticket_id": "R200", "new_date": "2026-11-22"},
        customer("Can I pick up R200 on 2026-11-22 instead?"),
    )
    assert "Request 1" in reply
    assert "has not changed yet" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_repair", {"ticket_id": "R200"}, customer("Delete R200"))
    assert "no tool named" in reply


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_repair", {}, customer("Is my bike done?"))
    assert "missing" in reply


def test_made_up_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair", {"ticket_id": "R201"}, customer("Where is R200?")
    )
    assert "has not given that ticket ID" in reply
