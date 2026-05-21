# Data Access and Local Files

Raw MethAgingDB data files are not committed to GitHub. This repository stores only code, documentation, schema definitions, and small static project assets.

## Where To Put Files

Place manually downloaded or exported files in:

```text
data/raw/
```

Expected local raw files can include:

- `methagingdb_datasets.csv` or `methagingdb_querydata.json`
- `methagingdb_dms_export.csv` or `methagingdb_dms_export.json`
- `methagingdb_dmr_export.csv` or `methagingdb_dmr_export.json`
- `methagingdb_epigenetic_clocks.csv` or `methagingdb_epigenetic_clocks.json`
- Optional `methagingdb_clock_features.csv` if CpG-level clock coefficients are obtained from a documented public source
- Optional selected Zenodo `.tar.gz` files, such as a small `GSE*.tar.gz` archive, for local inspection only

Processed derived tables are written to:

```text
data/processed/
```

These processed tables can be regenerated with:

```bash
python scripts/02_clean_data.py
```

## Licensing and Access Notes

MethAgingDB's Zenodo dataset is open under CC BY 4.0. The MethAgingDB website and publication should be cited when using the data. Do not commit large raw data archives, restricted data, private data, or local database files.

