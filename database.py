# database.py
# Author: Sultan Ali

import sqlite3


def query_all(db_file, sql, values=()):
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_repair(db_file, ticket_id):
    return query_one(
        db_file,
        "SELECT * FROM repairs WHERE ticket_id = ?",
        (ticket_id,),
    )


def find_part(db_file, name):
    return query_one(
        db_file,
        "SELECT * FROM parts WHERE name = ?",
        (name,),
    )


def part_names(db_file):
    rows = query_all(db_file, "SELECT name FROM parts")
    return [row["name"] for row in rows]


def add_change_request(db_file, ticket_id, new_value):
    return change(
        db_file,
        "INSERT INTO change_requests (ticket_id, new_value) VALUES (?, ?)",
        (ticket_id, new_value),
    )


def find_request(db_file, number):
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ?",
        ("waiting",),
    )


def approve_request(db_file, number):
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE repairs SET pickup_date = ? WHERE ticket_id = ?",
        (request["new_value"], request["ticket_id"]),
    )

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("approved", number),
    )

    return f"Request {number} approved."


def reject_request(db_file, number):
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )

    return f"Request {number} rejected."


def all_repairs(db_file):
    return query_all(db_file, "SELECT * FROM repairs")


def repairs_by_status(db_file):
    sql = (
        "SELECT status, COUNT(*) AS repairs "
        "FROM repairs GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_part_stock(db_file, name, stock):
    change(
        db_file,
        "UPDATE parts SET stock = ? WHERE name = ?",
        (stock, name),
    )

def reset_database(db_file):
    """Reset the database to its original sample data."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS parts")
    conn.execute("DROP TABLE IF EXISTS repairs")
    conn.commit()
    conn.close()
    create_tables(db_file)