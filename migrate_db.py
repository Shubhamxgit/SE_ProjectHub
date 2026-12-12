"""
SE ProjectHub - Database Schema Migration Script
------------------------------------------------
Safely upgrades the SQLite database schema to match SQLAlchemy models
WITHOUT deleting existing data, resetting tables, or dropping records.

Key Features:
1. Automatically creates a timestamped backup before any modifications.
2. Inspects existing SQLite tables and columns using PRAGMA table_info.
3. Adds only genuinely missing columns using safe 'ALTER TABLE ADD COLUMN' statements.
4. Idempotent: Never attempts to add an existing column.
5. Preserves all existing users, projects, memberships, and SDLC records.
"""

import os
import shutil
import sqlite3
from datetime import datetime
from config import BASE_DIR, Config
from app import create_app, db

def get_sqlite_column_type(col):
    """Maps SQLAlchemy Column type to SQLite compatible column type string."""
    from sqlalchemy.dialects import sqlite
    try:
        col_type_str = col.type.compile(dialect=sqlite.dialect())
    except Exception:
        col_type_str = str(col.type)
    return col_type_str.upper()

def run_migration(app=None):
    """
    Executes the safe database schema migration.
    Returns a dict with migration summary: backup_path, db_path, added_columns, preserved_records.
    """
    if app is None:
        app = create_app(Config)

    # 1. Determine exact database path
    db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    if db_uri.startswith('sqlite:///'):
        db_path = db_uri.replace('sqlite:///', '')
    else:
        db_path = os.path.join(BASE_DIR, 'instance', 'se_projecthub.db')

    db_path = os.path.abspath(db_path)
    if not os.path.exists(db_path):
        print(f"Database file does not exist at: {db_path}. Nothing to migrate.")
        return {'db_path': db_path, 'backup_path': None, 'added_columns': [], 'preserved_records': {}}

    # 2. Safety Requirement: Back up the SQLite database before applying migration
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_filename = f"se_projecthub_backup_{timestamp}.db"
    backup_path = os.path.join(os.path.dirname(db_path), backup_filename)
    shutil.copy2(db_path, backup_path)
    print(f"[BACKUP] Safe backup created at: {backup_path} ({os.path.getsize(backup_path)} bytes)")

    # 3. Connect to SQLite and record existing records count
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    db_tables = [row[0] for row in cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    ).fetchall()]

    preserved_records = {}
    for t in db_tables:
        count = cursor.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
        preserved_records[t] = count

    print(f"[INSPECT] Found {len(db_tables)} existing tables with record counts: {preserved_records}")

    added_columns = []

    # 4. Compare models with database columns
    with app.app_context():
        metadata_tables = db.metadata.tables

        for table_name, model_table in metadata_tables.items():
            if table_name not in db_tables:
                # Table does not exist at all, create it safely
                print(f"[MIGRATE] Table '{table_name}' does not exist in DB. Creating via SQLAlchemy...")
                model_table.create(bind=db.engine, checkfirst=True)
                added_columns.append(f"Table '{table_name}' created")
                continue

            # Query existing columns in SQLite for this table
            existing_cols_info = cursor.execute(f'PRAGMA table_info("{table_name}")').fetchall()
            existing_col_names = {col[1] for col in existing_cols_info}

            for col in model_table.columns:
                if col.name not in existing_col_names:
                    # Genuinely missing column!
                    col_type = get_sqlite_column_type(col)
                    # Check nullable / default requirements for SQLite ALTER TABLE
                    alter_stmt = f'ALTER TABLE "{table_name}" ADD COLUMN "{col.name}" {col_type}'
                    if col.default is not None:
                        val = col.default.arg if hasattr(col.default, 'arg') else col.default
                        if isinstance(val, (int, float)):
                            alter_stmt += f' DEFAULT {val}'
                        elif isinstance(val, str):
                            alter_stmt += f" DEFAULT '{val}'"
                    elif not col.nullable:
                        # SQLite requires DEFAULT if NOT NULL added to existing populated table
                        if 'INT' in col_type:
                            alter_stmt += ' DEFAULT 0'
                        else:
                            alter_stmt += " DEFAULT ''"

                    print(f"[MIGRATE] Adding missing column: {alter_stmt}")
                    cursor.execute(alter_stmt)
                    added_columns.append(f"{table_name}.{col.name} ({col_type})")
                else:
                    # Column already exists: do nothing (idempotence)
                    pass

        conn.commit()

        # 5. Verify records preserved
        post_migration_counts = {}
        for t in db_tables:
            count = cursor.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
            post_migration_counts[t] = count

        conn.close()

    # 6. Verify with SQLAlchemy query
    with app.app_context():
        from app.models import Project, User
        # Test query to ensure ORM reads all columns including newly added
        users_count = User.query.count()
        projects_count = Project.query.count()
        print(f"[VERIFY] SQLAlchemy successfully queried: {users_count} users, {projects_count} projects.")

    print("\n=== Migration Completed Successfully ===")
    print(f"Database File: {db_path}")
    print(f"Backup File:   {backup_path}")
    print(f"Columns Added: {added_columns if added_columns else 'None (Schema already up to date)'}")
    print(f"Records Preserved: {post_migration_counts}")

    return {
        'db_path': db_path,
        'backup_path': backup_path,
        'added_columns': added_columns,
        'preserved_records': post_migration_counts
    }

if __name__ == '__main__':
    run_migration()

