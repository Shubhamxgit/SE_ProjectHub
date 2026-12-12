import sqlite3
import os
from app import create_app, db
from app import models
from config import BASE_DIR, Config

def inspect():
    db_path = os.path.join(BASE_DIR, 'instance', 'se_projecthub.db')
    print("Database path:", db_path)
    print("Exists:", os.path.exists(db_path))

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    db_tables = [row[0] for row in cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';").fetchall()]
    print("\n=== SQLite Existing Tables ===")
    table_cols = {}
    table_counts = {}
    for t in db_tables:
        count = cursor.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
        cols = cursor.execute(f'PRAGMA table_info("{t}")').fetchall()
        table_cols[t] = {c[1]: {'type': c[2], 'nullable': not c[3], 'dflt': c[4], 'pk': c[5]} for c in cols}
        table_counts[t] = count
        print(f"Table '{t}' ({count} records):")
        for col_name, info in table_cols[t].items():
            print(f"   - {col_name}: {info['type']} (nullable={info['nullable']})")

    conn.close()

    app = create_app(Config)
    with app.app_context():
        print("\n=== SQLAlchemy Model Tables & Columns ===")
        metadata_tables = db.metadata.tables
        for table_name, table in metadata_tables.items():
            print(f"\nModel Table '{table_name}':")
            model_cols = [c.name for c in table.columns]
            print(f"   Model columns: {model_cols}")
            if table_name not in table_cols:
                print(f"   [MISSING TABLE IN DB]: {table_name}")
            else:
                existing_in_db = set(table_cols[table_name].keys())
                missing_in_db = [c for c in table.columns if c.name not in existing_in_db]
                if missing_in_db:
                    print(f"   [MISSING COLUMNS IN DB]: {[c.name for c in missing_in_db]}")
                    for col in missing_in_db:
                        print(f"      -> {col.name}: type={col.type}, nullable={col.nullable}, default={col.default}")
                else:
                    print("   [OK] All model columns exist in DB.")

if __name__ == '__main__':
    inspect()
