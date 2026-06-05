from db import StoreDB

SAMPLE_STORES = [
    ("Sunrise Grocery", "555-456-7890"),
    ("Maple Pharmacy", "555-567-8901"),
    ("Lakeview Books", "555-678-9012"),
    ("TechHub", "555-789-0123"),
    ("Garden Market", "555-890-1234"),
]


def seed_stores(db: StoreDB):
    for name, phone in SAMPLE_STORES:
        db.save_store(name, phone)
    print(f"Seeded {len(SAMPLE_STORES)} store records into '{db.conn.execute('PRAGMA database_list').fetchone()[2]}'")


def list_stores(db: StoreDB):
    cur = db.conn.execute("SELECT id, name, phone, created_at FROM stores ORDER BY id")
    rows = cur.fetchall()

    if not rows:
        print("No stores found.")
        return

    print("Current stores:")
    for row in rows:
        print(f"- {row[1]}: {row[2]} (created: {row[3]})")


if __name__ == "__main__":
    db = StoreDB()
    seed_stores(db)
    print()
    list_stores(db)
