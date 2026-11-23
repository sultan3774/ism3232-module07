CREATE TABLE IF NOT EXISTS repairs (
    ticket_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    bike TEXT NOT NULL,
    status TEXT NOT NULL,
    pickup_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS parts (
    name TEXT PRIMARY KEY,
    price REAL NOT NULL,
    stock INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO repairs VALUES
    ('R200', 'Jordan Lee', 'road bike', 'in repair', '2026-11-20'),
    ('R201', 'Priya Nair', 'kids bike', 'ready', '2026-11-18'),
    ('R202', 'Alex Smith', 'mountain bike', 'waiting for parts', '2026-11-25'),
    ('R203', 'Emma Brown', 'hybrid bike', 'ready', '2026-11-24'),
    ('R204', 'Sam Wilson', 'road bike', 'in repair', '2026-11-26');

INSERT OR IGNORE INTO parts VALUES
    ('inner tube', 8.00, 25),
    ('brake pads', 15.00, 0),
    ('bike chain', 20.00, 10),
    ('pedals', 25.00, 8),
    ('tire', 30.00, 12);