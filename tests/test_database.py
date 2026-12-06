import database


def make_db(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_repairs(db_file)) == 5


def test_find_repair_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_repair(db_file, "R200")["status"] == "in repair"
    assert database.find_repair(db_file, "R999") is None


def test_sql_in_ticket_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_repair(db_file, "R200' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "R200", "2026-11-22")
    assert number == 1
    assert database.find_request(db_file, number)["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 1


def test_approve_changes_pickup_date_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R200", "2026-11-22")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-11-22"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R200", "2026-11-22")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-11-20"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.waiting_requests(db_file) == []


def test_repairs_by_status(tmp_path):
    db_file = make_db(tmp_path)
    assert database.repairs_by_status(db_file) == [
        {"status": "in repair", "repairs": 2},
        {"status": "ready", "repairs": 2},
        {"status": "waiting for parts", "repairs": 1},
    ]


def test_set_part_stock(tmp_path):
    db_file = make_db(tmp_path)
    database.set_part_stock(db_file, "brake pads", 15)
    assert database.find_part(db_file, "brake pads")["stock"] == 15


def test_stock_other_rows_unchanged(tmp_path):
    db_file = make_db(tmp_path)
    database.set_part_stock(db_file, "brake pads", 15)
    assert database.find_part(db_file, "inner tube")["stock"] == 25
