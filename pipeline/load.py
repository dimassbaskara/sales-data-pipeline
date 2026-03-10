import pandas as pd
from sqlalchemy import create_engine, text
from db_config import get_connection_url


def get_engine():
    url = get_connection_url()
    return create_engine(url)


def run_migrations(engine) -> None:
    """Run SQL migration files to ensure tables exist before loading."""
    import os
    migrations_dir = os.path.join(os.path.dirname(__file__), "..", "migrations")
    migration_files = sorted(f for f in os.listdir(migrations_dir) if f.endswith(".sql"))

    with engine.connect() as conn:
        for filename in migration_files:
            filepath = os.path.join(migrations_dir, filename)
            print(f"[LOAD] Running migration: {filename}")
            with open(filepath, "r") as f:
                sql = f.read()
            conn.execute(text(sql))
            conn.commit()


def load(df: pd.DataFrame, table_name: str = "sales", if_exists: str = "replace") -> None:
    print(f"[LOAD] Connecting to database...")
    engine = get_engine()

    run_migrations(engine)

    print(f"[LOAD] Loading {len(df)} rows into table '{table_name}'...")
    df.to_sql(
        name=table_name,
        con=engine,
        if_exists=if_exists,
        index=False,
        method="multi",
    )

    with engine.connect() as conn:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
    print(f"[LOAD] Done! Table '{table_name}' now has {count} rows.")
