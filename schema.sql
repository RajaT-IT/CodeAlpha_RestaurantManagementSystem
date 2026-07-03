-- 1. Menu Table
CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    category TEXT NOT NULL
);

-- 2. Tables (Restaurant Seating)
CREATE TABLE IF NOT EXISTS restaurant_tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_number INTEGER UNIQUE NOT NULL,
    capacity INTEGER NOT NULL,
    status TEXT DEFAULT 'Available' -- Available ya Booked
);

-- 3. Reservations Table
CREATE TABLE IF NOT EXISTS reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    table_id INTEGER,
    reservation_time TEXT NOT NULL,
    FOREIGN KEY (table_id) REFERENCES restaurant_tables(id)
);

-- 4. Orders Table
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER,
    total_amount REAL DEFAULT 0.0,
    status TEXT DEFAULT 'Pending', -- Pending, Served, Paid
    FOREIGN KEY (table_id) REFERENCES restaurant_tables(id)
);

-- 5. Inventory Table
CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT UNIQUE NOT NULL,
    quantity REAL NOT NULL -- e.g., in kg or units
);