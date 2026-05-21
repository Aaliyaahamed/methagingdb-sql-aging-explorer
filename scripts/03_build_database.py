"""Build the DuckDB database from processed CSV files."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

try:
    import duckdb
except ModuleNotFoundError:
    print("DuckDB is not installed.")
    print("Install dependencies first: pip install -r requirements.txt")
    sys.exit(1)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
DB_PATH = OUTPUTS_DIR / "methagingdb_aging_explorer.duckdb"
SQL_DIR = PROJECT_ROOT / "sql"


TABLE_COLUMNS = {
    "datasets": [
        "dataset_id",
        "source_name",
        "source_dataset_accession",
        "species",
        "tissue",
        "sample_size",
        "platform",
        "age_range",
        "disease_context",
        "study_title",
        "publication_or_accession",
        "publication_url",
        "publication_year",
        "source_file",
    ],
    "cpg_sites": [
        "cpg_id",
        "chromosome",
        "position",
        "gene_symbol",
        "genomic_context",
        "island_context",
        "source_file",
    ],
    "methylation_signatures": [
        "signature_id",
        "dataset_id",
        "cpg_id",
        "tissue",
        "species",
        "direction_with_age",
        "effect_size",
        "p_value",
        "adjusted_p_value",
        "analysis_type",
        "source_file",
    ],
    "differential_regions": [
        "region_signature_id",
        "dataset_id",
        "region_id",
        "chromosome",
        "start_position",
        "end_position",
        "width",
        "gene_symbol",
        "tissue",
        "species",
        "dmr_type",
        "source_file",
    ],
    "epigenetic_clocks": [
        "clock_name",
        "title",
        "journal",
        "omics",
        "resolution",
        "publication_year",
        "source_url",
        "source_file",
    ],
    "epigenetic_clock_features": [
        "clock_name",
        "cpg_id",
        "coefficient",
        "clock_type",
        "source",
    ],
}


def run_sql_file(connection: duckdb.DuckDBPyConnection, path: Path) -> None:
    connection.execute(path.read_text(encoding="utf-8"))


def load_table(connection: duckdb.DuckDBPyConnection, table_name: str, filename: str) -> int:
    path = PROCESSED_DIR / filename
    columns = TABLE_COLUMNS[table_name]
    if not path.exists():
        print(f"skipping {table_name}: {filename} not found")
        return 0

    df = pd.read_csv(path)
    if df.empty:
        print(f"skipping {table_name}: {filename} has 0 rows")
        return 0

    for column in columns:
        if column not in df.columns:
            df[column] = pd.NA
    df = df[columns]

    if table_name == "epigenetic_clock_features":
        add_missing_clock_feature_cpgs(connection, df)

    view_name = f"df_{table_name}"
    connection.register(view_name, df)
    column_sql = ", ".join(columns)
    connection.execute(f"INSERT INTO {table_name} ({column_sql}) SELECT {column_sql} FROM {view_name}")
    connection.unregister(view_name)
    print(f"loaded {table_name}: {len(df)} rows")
    return len(df)


def add_missing_clock_feature_cpgs(connection: duckdb.DuckDBPyConnection, df: pd.DataFrame) -> None:
    """Clock features can reference CpGs absent from the current DMS subset."""
    cpgs = pd.DataFrame({"cpg_id": df["cpg_id"].dropna().drop_duplicates()})
    if cpgs.empty:
        return
    connection.register("clock_feature_cpgs", cpgs)
    connection.execute(
        """
        INSERT INTO cpg_sites (cpg_id)
        SELECT cpg_id
        FROM clock_feature_cpgs
        WHERE cpg_id NOT IN (SELECT cpg_id FROM cpg_sites)
        """
    )
    connection.unregister("clock_feature_cpgs")


def print_validation_counts(connection: duckdb.DuckDBPyConnection) -> None:
    print("\nValidation counts:")
    for table in TABLE_COLUMNS:
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  - {table}: {count}")
    for static_table in ["genes", "gene_sets"]:
        count = connection.execute(f"SELECT COUNT(*) FROM {static_table}").fetchone()[0]
        print(f"  - {static_table}: {count}")


def main() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(DB_PATH))

    print(f"Building database: {DB_PATH.relative_to(PROJECT_ROOT)}")
    run_sql_file(connection, SQL_DIR / "00_schema.sql")

    load_table(connection, "datasets", "datasets.csv")
    load_table(connection, "cpg_sites", "cpg_sites.csv")
    load_table(connection, "methylation_signatures", "methylation_signatures.csv")
    load_table(connection, "differential_regions", "differential_regions.csv")
    load_table(connection, "epigenetic_clocks", "epigenetic_clocks.csv")
    load_table(connection, "epigenetic_clock_features", "epigenetic_clock_features.csv")

    run_sql_file(connection, SQL_DIR / "02_clean_data.sql")
    run_sql_file(connection, SQL_DIR / "03_create_views.sql")
    print_validation_counts(connection)

    connection.close()
    print("\nDatabase build complete.")
    print("Next step: python scripts/04_export_results.py")


if __name__ == "__main__":
    main()

