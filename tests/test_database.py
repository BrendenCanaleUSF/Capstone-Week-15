import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_repairs(db_file)) == 5
    assert len(database.part_names(db_file)) == 5


def test_find_repair_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    repair = database.find_repair(db_file, "R200")
    assert repair["customer"] == "Jordan Lee"
    assert repair["status"] == "in repair"
    assert database.find_repair(db_file, "r200") is None
    assert database.find_repair(db_file, "R999") is None


def test_sql_in_a_ticket_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_repair(db_file, "R200' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    first = database.add_change_request(db_file, "R200", "2026-11-22")
    second = database.add_change_request(db_file, "R201", "2026-11-25")
    assert first == 1
    assert second == 2
    waiting = database.waiting_requests(db_file)
    assert len(waiting) == 2
    assert waiting[0]["status"] == "waiting"


def test_approve_changes_the_pickup_date_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R200", "2026-11-22")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-11-22"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R200", "2026-11-22")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-11-20"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.waiting_requests(db_file) == []


def test_repairs_by_status_counts_repairs(tmp_path):
    db_file = make_db(tmp_path)
    report = database.repairs_by_status(db_file)
    assert report == [
        {"status": "in repair", "repairs": 2},
        {"status": "ready", "repairs": 2},
        {"status": "waiting for parts", "repairs": 1},
    ]


def test_set_part_stock_updates_chosen_part(tmp_path):
    db_file = make_db(tmp_path)
    database.set_part_stock(db_file, "brake pads", 15)
    assert database.find_part(db_file, "brake pads")["stock"] == 15


def test_set_part_stock_leaves_other_parts_unchanged(tmp_path):
    db_file = make_db(tmp_path)
    before = database.find_part(db_file, "inner tube")["stock"]
    database.set_part_stock(db_file, "brake pads", 15)
    assert database.find_part(db_file, "inner tube")["stock"] == before
