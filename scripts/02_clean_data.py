"""Clean local MethAgingDB raw exports into normalized CSV tables."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Iterable

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def normalize_name(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result.columns = [normalize_name(str(col)) for col in result.columns]
    return result


def load_json_or_csv(candidates: Iterable[str]) -> tuple[pd.DataFrame, str | None]:
    """Load the first matching raw file from data/raw."""
    for filename in candidates:
        path = RAW_DIR / filename
        if not path.exists():
            continue

        if path.suffix.lower() == ".json":
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, dict) and isinstance(payload.get("data"), list):
                df = pd.DataFrame(payload["data"])
            elif isinstance(payload, list):
                df = pd.DataFrame(payload)
            else:
                df = pd.DataFrame()
        else:
            df = pd.read_csv(path, sep=None, engine="python")

        return normalize_columns(df), path.name

    return pd.DataFrame(), None


def col(df: pd.DataFrame, *names: str) -> pd.Series:
    """Return the first matching column or an all-null series."""
    for name in names:
        normalized = normalize_name(name)
        if normalized in df.columns:
            return df[normalized]
    return pd.Series([pd.NA] * len(df))


def text_col(df: pd.DataFrame, *names: str) -> pd.Series:
    return col(df, *names).astype("string").str.strip().replace({"": pd.NA})


def upper_gene(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().str.upper().replace({"": pd.NA})


def clean_chromosome(series: pd.Series) -> pd.Series:
    return (
        series.astype("string")
        .str.strip()
        .str.replace(r"^chr", "", case=False, regex=True)
        .replace({"": pd.NA})
    )


def stable_id(*parts: object) -> str:
    raw = "|".join("" if pd.isna(part) else str(part) for part in parts)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def write_csv(df: pd.DataFrame, filename: str, columns: list[str]) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    output = df.copy()
    for column in columns:
        if column not in output.columns:
            output[column] = pd.NA
    output = output[columns]
    output.to_csv(PROCESSED_DIR / filename, index=False)
    print(f"wrote data/processed/{filename}: {len(output)} rows")


def clean_datasets() -> None:
    df, source_file = load_json_or_csv(
        [
            "methagingdb_querydata.json",
            "methagingdb_datasets.json",
            "methagingdb_datasets.csv",
            "datasets.csv",
        ]
    )
    columns = [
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
    ]
    if df.empty:
        write_csv(pd.DataFrame(), "datasets.csv", columns)
        return

    output = pd.DataFrame(
        {
            "dataset_id": text_col(df, "ID", "dataset_id"),
            "source_name": "MethAgingDB",
            "source_dataset_accession": text_col(df, "GSE", "accession"),
            "species": text_col(df, "species"),
            "tissue": text_col(df, "tissue"),
            "sample_size": pd.to_numeric(col(df, "number_of_samples", "sample_size"), errors="coerce").astype("Int64"),
            "platform": text_col(df, "platform"),
            "age_range": text_col(df, "Age_Range", "age_range"),
            "disease_context": text_col(df, "Disease", "disease_context"),
            "study_title": text_col(df, "study", "title"),
            "publication_or_accession": text_col(df, "GSE", "publication_or_accession"),
            "publication_url": text_col(df, "url", "publication_url"),
            "publication_year": pd.to_numeric(col(df, "year", "publication_year"), errors="coerce").astype("Int64"),
            "source_file": source_file,
        }
    )
    write_csv(output.drop_duplicates("dataset_id"), "datasets.csv", columns)


def clean_dms() -> None:
    df, source_file = load_json_or_csv(
        [
            "methagingdb_dms_export.json",
            "methagingdb_dms_export.csv",
            "dms_export.csv",
        ]
    )
    cpg_columns = [
        "cpg_id",
        "chromosome",
        "position",
        "gene_symbol",
        "genomic_context",
        "island_context",
        "source_file",
    ]
    signature_columns = [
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
    ]
    if df.empty:
        write_csv(pd.DataFrame(), "cpg_sites.csv", cpg_columns)
        write_csv(pd.DataFrame(), "methylation_signatures.csv", signature_columns)
        return

    cpg_id = text_col(df, "site_id", "Site ID", "cpg_id")
    gene_symbol = upper_gene(col(df, "gene", "gene_symbol"))
    chromosome = clean_chromosome(col(df, "CHR", "chromosome"))
    position = pd.to_numeric(col(df, "MAPINFO", "position"), errors="coerce").astype("Int64")

    cpg_sites = pd.DataFrame(
        {
            "cpg_id": cpg_id,
            "chromosome": chromosome,
            "position": position,
            "gene_symbol": gene_symbol,
            "genomic_context": pd.NA,
            "island_context": pd.NA,
            "source_file": source_file,
        }
    )
    cpg_sites = cpg_sites.dropna(subset=["cpg_id"]).drop_duplicates("cpg_id")

    effect_size = pd.to_numeric(col(df, "logFC", "effect_size", "value"), errors="coerce")
    direction = effect_size.map(
        lambda value: (
            "hypermethylated_with_age"
            if pd.notna(value) and value > 0
            else "hypomethylated_with_age"
            if pd.notna(value) and value < 0
            else "not_reported"
        )
    )
    tissue = text_col(df, "tissue")
    species = text_col(df, "Sapiens", "species")
    analysis_type = text_col(df, "DMP_type", "DMS type", "analysis_type")

    signatures = pd.DataFrame(
        {
            "dataset_id": text_col(df, "dataset_id"),
            "cpg_id": cpg_id,
            "tissue": tissue,
            "species": species,
            "direction_with_age": direction,
            "effect_size": effect_size,
            "p_value": pd.to_numeric(col(df, "P_Value", "P-Value", "p_value"), errors="coerce"),
            "adjusted_p_value": pd.to_numeric(col(df, "adjusted_p_value", "adj_p_value"), errors="coerce"),
            "analysis_type": analysis_type,
            "source_file": source_file,
        }
    )
    signatures.insert(
        0,
        "signature_id",
        [
            "dms_" + stable_id(source_file, idx, row.cpg_id, row.tissue, row.species, row.analysis_type)
            for idx, row in signatures.iterrows()
        ],
    )
    signatures = signatures.dropna(subset=["cpg_id"]).drop_duplicates("signature_id")

    write_csv(cpg_sites, "cpg_sites.csv", cpg_columns)
    write_csv(signatures, "methylation_signatures.csv", signature_columns)


def clean_dmr() -> None:
    df, source_file = load_json_or_csv(
        [
            "methagingdb_dmr_export.json",
            "methagingdb_dmr_export.csv",
            "dmr_export.csv",
        ]
    )
    columns = [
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
    ]
    if df.empty:
        write_csv(pd.DataFrame(), "differential_regions.csv", columns)
        return

    output = pd.DataFrame(
        {
            "dataset_id": text_col(df, "dataset_id"),
            "region_id": text_col(df, "region_id", "Region"),
            "chromosome": clean_chromosome(col(df, "CHR", "chromosome")),
            "start_position": pd.to_numeric(col(df, "start", "Start"), errors="coerce").astype("Int64"),
            "end_position": pd.to_numeric(col(df, "end", "End"), errors="coerce").astype("Int64"),
            "width": pd.to_numeric(col(df, "width", "Width"), errors="coerce").astype("Int64"),
            "gene_symbol": upper_gene(col(df, "gene", "gene_symbol")),
            "tissue": text_col(df, "tissue"),
            "species": text_col(df, "Sapiens", "species"),
            "dmr_type": text_col(df, "DMR_type", "DMR type"),
            "source_file": source_file,
        }
    )
    output.insert(
        0,
        "region_signature_id",
        [
            "dmr_" + stable_id(source_file, idx, row.region_id, row.tissue, row.species, row.dmr_type)
            for idx, row in output.iterrows()
        ],
    )
    output = output.dropna(subset=["region_id"]).drop_duplicates("region_signature_id")
    write_csv(output, "differential_regions.csv", columns)


def clean_clocks() -> None:
    df, source_file = load_json_or_csv(
        [
            "methagingdb_epigenetic_clocks.json",
            "methagingdb_epigenetic_clocks.csv",
            "epigenetic_clocks.csv",
        ]
    )
    columns = [
        "clock_name",
        "title",
        "journal",
        "omics",
        "resolution",
        "publication_year",
        "source_url",
        "source_file",
    ]
    if df.empty:
        write_csv(pd.DataFrame(), "epigenetic_clocks.csv", columns)
        return

    output = pd.DataFrame(
        {
            "clock_name": text_col(df, "Tool", "clock_name"),
            "title": text_col(df, "Title", "title"),
            "journal": text_col(df, "Journal", "journal"),
            "omics": text_col(df, "Omics", "omics"),
            "resolution": text_col(df, "Resolution", "resolution"),
            "publication_year": pd.to_numeric(col(df, "Year", "publication_year"), errors="coerce").astype("Int64"),
            "source_url": text_col(df, "url", "source_url"),
            "source_file": source_file,
        }
    )
    output = output.dropna(subset=["clock_name"]).drop_duplicates("clock_name")
    write_csv(output, "epigenetic_clocks.csv", columns)


def clean_clock_features() -> None:
    df, source_file = load_json_or_csv(
        [
            "methagingdb_clock_features.json",
            "methagingdb_clock_features.csv",
            "clock_features.csv",
        ]
    )
    columns = ["clock_name", "cpg_id", "coefficient", "clock_type", "source"]
    if df.empty:
        write_csv(pd.DataFrame(), "epigenetic_clock_features.csv", columns)
        return

    output = pd.DataFrame(
        {
            "clock_name": text_col(df, "clock_name", "clock"),
            "cpg_id": text_col(df, "cpg_id", "CpG", "probe"),
            "coefficient": pd.to_numeric(col(df, "coefficient", "coef", "weight"), errors="coerce"),
            "clock_type": text_col(df, "clock_type", "type"),
            "source": text_col(df, "source"),
        }
    )
    output["source"] = output["source"].fillna(source_file)
    output = output.dropna(subset=["clock_name", "cpg_id"]).drop_duplicates(["clock_name", "cpg_id"])
    write_csv(output, "epigenetic_clock_features.csv", columns)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    clean_datasets()
    clean_dms()
    clean_dmr()
    clean_clocks()
    clean_clock_features()

    print("\nCleaning complete.")
    print("Next step: python scripts/03_build_database.py")


if __name__ == "__main__":
    main()

