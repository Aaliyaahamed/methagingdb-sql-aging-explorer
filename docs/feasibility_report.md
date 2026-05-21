# Feasibility Report

## Executive Summary

MethAgingDB is feasible for a polished 2-3 weekend SQL portfolio project, but only with a constrained scope. The public website provides structured dataset metadata, DMS tables, DMR tables, gene-centric summaries, and an epigenetic clock catalog through the web interface. The full Zenodo data release is open and directly downloadable, but it contains 75 compressed dataset archives totaling about 31 GB, which is too large for a beginner-friendly SQL portfolio repository.

Recommended decision: **Go, with scope limits.** Use small public query exports and selected manually downloaded files. Do not attempt to bulk-import the full matrix archive.

## Go / No-Go Recommendation

**Go** for a portfolio-scale SQL explorer using:

- MethAgingDB dataset metadata.
- Filtered DMS exports.
- Filtered DMR exports.
- Gene-centric DMS/DMR exports for aging-relevant genes.
- Epigenetic clock catalog metadata.
- Optional clock CpG coefficient data only if a documented public source is supplied later.

**No-go** for a full reimplementation of MethAgingDB or a full 93-dataset methylation matrix warehouse in a 2-3 weekend project.

## What Was Investigated

Sources checked on May 20, 2026:

- MethAgingDB website: https://methagingdb.biox-nku.cn/
- MethAgingDB Scientific Data article: https://doi.org/10.1038/s41597-025-05538-z
- MethAgingDB Zenodo record: https://zenodo.org/records/15714493
- MethAgingDB GitHub repository: https://github.com/BioX-NKU/MethAgingDB
- Public front-end JavaScript and public query endpoints used by the MethAgingDB website.

## Findings

### 1. Downloadable Data Files

The confirmed downloadable bulk data source is the Zenodo record. It contains 75 `.tar.gz` files named by GEO accession. The files are directly downloadable from Zenodo and total about 31.0 GB in decimal units, or about 28.9 GiB.

The GitHub repository contains analysis scripts and a README, but not the full data tables. Confirmed repository files include:

- `getDMS.R`
- `getDMS_continuous.R`
- `getDMR.R`
- `getDMR_Bumphunter.R`
- `getDMR_DMRcate.R`
- `run_PCA.py`
- `run_PCA_removeXY.py`
- `run_tSNE.py`
- `run_tSNE_removeXY.py`

The website also exposes structured query results through public endpoints used by the JavaScript interface. These behave like API outputs, but they are not presented as a formal bulk-download API in the documentation.

### 2. Precomputed Summary Tables

Confirmed through the website/front-end behavior:

| Data type | Confirmed? | Notes |
|---|---:|---|
| Dataset metadata table | Yes | `querydata.php` returned 93 rows with dataset ID, GSE, species, tissue, sample size, disease, study, year, URL, and age range. |
| DMS table | Yes | `queryDMS.php` returned structured DMS rows with CpG ID, tissue, chromosome, position, logFC, p-value, gene, DMP type, and species. |
| DMR table | Yes | `query_DMR.php` returned structured DMR rows with region, tissue, chromosome, start, end, width, gene, DMR type, and species. |
| Gene-level aging summaries | Partial | Gene-centric endpoints return DMS/DMR rows for a queried gene plus basic gene info. |
| Tissue-specific methylation summaries | Partial | Tissue is included in DMS/DMR query filters and output rows. |
| CpG-to-gene annotation | Partial | DMS outputs include nearest/associated gene symbols; full manifest-style context was not confirmed as a separate downloadable table. |
| Epigenetic clock table | Yes | `query_ECS.php` returned 42 clock/tool metadata rows. |
| Epigenetic clock CpG coefficients | Not confirmed | The website confirms a clock catalog, but a public bulk CpG coefficient table was not found during this check. |
| Dataset-level matrix files | Yes | Zenodo `.tar.gz` files contain preprocessed methylation matrices and metadata. A small archive inspection found `<GSE>_count_matrix.csv` and `<GSE>_meta.csv`. |

### 3. File Formats

Confirmed formats:

- Zenodo bulk files: `.tar.gz`
- Inside at least one sampled Zenodo archive: `.csv`
- Website query results: JSON returned to the front end; CSV can be generated client-side through the browser interface
- GitHub repository: `.R`, `.py`, `.md`, `.png`, `LICENSE`

Potential but not confirmed as public bulk downloads:

- Full DMS/DMR summary tables as standalone CSV/TSV files.
- CpG-to-gene manifest annotation files.
- Epigenetic clock CpG coefficient files.

### 4. Approximate File Sizes

The Zenodo record reports 31.0 GB total. File sizes range from about 1.8 MB to 3.23 GB. The public website query outputs are much smaller for filtered requests.

Sample endpoint checks:

| Source | Format | Rows observed | Approximate size observed | Notes |
|---|---|---:|---:|---|
| `querydata.php` | JSON | 93 | 30.9 KB | Dataset metadata. |
| `query_ECS.php` | JSON | 42 | 10.4 KB | Epigenetic clock catalog. |
| `queryDMS.php` filtered to liver, human, `20_40` | JSON | 148 | 27.9 KB | DMS summary subset. |
| `query_DMR.php` filtered to brain, human | JSON | 7 | 1.2 KB | DMR summary subset. |
| `query_SBG.php` for `TERT` | JSON | 377 | 70.6 KB | Gene-centric DMS subset. |
| Zenodo `GSE22595.tar.gz` | tar.gz | NA | 1.8 MB on Zenodo | Sampled archive contained `GSE22595_count_matrix.csv` and `GSE22595_meta.csv`. |

### 5. Direct Download Versus JavaScript Interface

Zenodo files are directly downloadable. The website is JavaScript-rendered, and the DMS/DMR pages generate CSV exports client-side from fetched JSON results. The public endpoints can be queried directly, but they are discovered from the website front end rather than presented as a formal documented API.

### 6. Access Barriers

No login, request approval, or captcha was found for the checked resources. Main barriers are practical rather than administrative:

- Full Zenodo release is large for a portfolio project.
- DMS/DMR interface warns when a query reaches the 5,000-row display limit.
- Query endpoints are public but not documented as a stable API contract.
- No single bulk DMS/DMR download file was confirmed.
- No public bulk epigenetic clock CpG coefficient file was confirmed.

### 7. SQLite or DuckDB Feasibility

DuckDB is a good fit. The portfolio-scale subset is small, structured, and tabular. DuckDB also makes it easy to read CSV files, run analytical SQL, create views, and export summaries.

SQLite would also work for small exports, but DuckDB is preferable for analytical queries and reproducible CSV/Parquet-style workflows.

### 8. Recommended MethAgingDB Subset

Recommended scope:

1. Dataset metadata: all 93 dataset rows from `querydata.php`.
2. DMS subset: filtered DMS exports for selected tissues and comparison types. Suggested first subset:
   - Human blood
   - Human brain
   - Human liver
   - Human skin or muscle if available in the DMS filter
   - `YoungvsOld`, `Continuous`, and major age-bin comparisons where available
3. DMR subset: filtered DMR exports for selected tissues and species.
4. Gene-centric subset for curated biological aging genes:
   - Telomere biology: `TERT`, `TERC`, `TERF1`, `TERF2`, `POT1`, `TINF2`, `ACD`, `DKC1`
   - Cellular senescence: `CDKN2A`, `CDKN1A`, `TP53`, `LMNB1`
   - Stress biology / HPA axis: `FKBP5`, `NR3C1`, `CRH`, `CRHR1`
   - Inflammation: `IL6`, `TNF`, `CRP`, `NFKB1`
   - Mitochondrial biology: `TFAM`, `POLG`, `MTOR`, `SIRT1`
5. Epigenetic clock catalog: all 42 rows from `query_ECS.php`.

This subset is small enough for a public GitHub project and rich enough to demonstrate SQL joins, biological metadata normalization, ranking, CTEs, window functions, views, and pathway-style summaries.

## Zenodo File Inventory

| File | Format | Size | Access |
|---|---|---:|---|
| GSE102177.tar.gz | tar.gz | 144.4 MB | Direct Zenodo API link |
| GSE103911.tar.gz | tar.gz | 256.3 MB | Direct Zenodo API link |
| GSE105123.tar.gz | tar.gz | 423.3 MB | Direct Zenodo API link |
| GSE106648.tar.gz | tar.gz | 951.0 MB | Direct Zenodo API link |
| GSE107459.tar.gz | tar.gz | 495.2 MB | Direct Zenodo API link |
| GSE107737.tar.gz | tar.gz | 96.6 MB | Direct Zenodo API link |
| GSE112696.tar.gz | tar.gz | 49.2 MB | Direct Zenodo API link |
| GSE120137.tar.gz | tar.gz | 248.6 MB | Direct Zenodo API link |
| GSE121141.tar.gz | tar.gz | 3.23 GB | Direct Zenodo API link |
| GSE125105.tar.gz | tar.gz | 2.67 GB | Direct Zenodo API link |
| GSE128235.tar.gz | tar.gz | 1.85 GB | Direct Zenodo API link |
| GSE17448.tar.gz | tar.gz | 2.0 MB | Direct Zenodo API link |
| GSE19711.tar.gz | tar.gz | 60.5 MB | Direct Zenodo API link |
| GSE20236.tar.gz | tar.gz | 11.7 MB | Direct Zenodo API link |
| GSE20242.tar.gz | tar.gz | 4.0 MB | Direct Zenodo API link |
| GSE22595.tar.gz | tar.gz | 1.8 MB | Direct Zenodo API link |
| GSE25892.tar.gz | tar.gz | 14.7 MB | Direct Zenodo API link |
| GSE26126.tar.gz | tar.gz | 12.3 MB | Direct Zenodo API link |
| GSE27317.tar.gz | tar.gz | 8.4 MB | Direct Zenodo API link |
| GSE28746.tar.gz | tar.gz | 9.7 MB | Direct Zenodo API link |
| GSE30870.tar.gz | tar.gz | 80.3 MB | Direct Zenodo API link |
| GSE32393.tar.gz | tar.gz | 15.7 MB | Direct Zenodo API link |
| GSE34035.tar.gz | tar.gz | 16.5 MB | Direct Zenodo API link |
| GSE34257.tar.gz | tar.gz | 9.8 MB | Direct Zenodo API link |
| GSE34639.tar.gz | tar.gz | 126.0 MB | Direct Zenodo API link |
| GSE36054.tar.gz | tar.gz | 257.0 MB | Direct Zenodo API link |
| GSE36166.tar.gz | tar.gz | 3.4 MB | Direct Zenodo API link |
| GSE36642.tar.gz | tar.gz | 16.9 MB | Direct Zenodo API link |
| GSE36812.tar.gz | tar.gz | 5.6 MB | Direct Zenodo API link |
| GSE37008.tar.gz | tar.gz | 12.2 MB | Direct Zenodo API link |
| GSE37988.tar.gz | tar.gz | 14.4 MB | Direct Zenodo API link |
| GSE38291.tar.gz | tar.gz | 2.4 MB | Direct Zenodo API link |
| GSE38608.tar.gz | tar.gz | 5.7 MB | Direct Zenodo API link |
| GSE38873.tar.gz | tar.gz | 19.2 MB | Direct Zenodo API link |
| GSE40279.tar.gz | tar.gz | 840.6 MB | Direct Zenodo API link |
| GSE41037.tar.gz | tar.gz | 80.7 MB | Direct Zenodo API link |
| GSE41169.tar.gz | tar.gz | 190.0 MB | Direct Zenodo API link |
| GSE42861.tar.gz | tar.gz | 2.67 GB | Direct Zenodo API link |
| GSE49904.tar.gz | tar.gz | 8.3 MB | Direct Zenodo API link |
| GSE49905.tar.gz | tar.gz | 9.0 MB | Direct Zenodo API link |
| GSE49907.tar.gz | tar.gz | 9.6 MB | Direct Zenodo API link |
| GSE49908.tar.gz | tar.gz | 6.0 MB | Direct Zenodo API link |
| GSE51032.tar.gz | tar.gz | 3.13 GB | Direct Zenodo API link |
| GSE51057.tar.gz | tar.gz | 1.24 GB | Direct Zenodo API link |
| GSE52266.tar.gz | tar.gz | 19.9 MB | Direct Zenodo API link |
| GSE52588.tar.gz | tar.gz | 172.5 MB | Direct Zenodo API link |
| GSE53740.tar.gz | tar.gz | 955.7 MB | Direct Zenodo API link |
| GSE56606.tar.gz | tar.gz | 8.4 MB | Direct Zenodo API link |
| GSE57285.tar.gz | tar.gz | 9.7 MB | Direct Zenodo API link |
| GSE58119.tar.gz | tar.gz | 31.7 MB | Direct Zenodo API link |
| GSE58129.tar.gz | tar.gz | 11.7 MB | Direct Zenodo API link |
| GSE59065.tar.gz | tar.gz | 1.14 GB | Direct Zenodo API link |
| GSE59274.tar.gz | tar.gz | 7.4 MB | Direct Zenodo API link |
| GSE60012.tar.gz | tar.gz | 158.4 MB | Direct Zenodo API link |
| GSE61496.tar.gz | tar.gz | 1.21 GB | Direct Zenodo API link |
| GSE63384.tar.gz | tar.gz | 7.1 MB | Direct Zenodo API link |
| GSE64495.tar.gz | tar.gz | 273.2 MB | Direct Zenodo API link |
| GSE67507.tar.gz | tar.gz | 905.7 MB | Direct Zenodo API link |
| GSE67530.tar.gz | tar.gz | 566.0 MB | Direct Zenodo API link |
| GSE69270.tar.gz | tar.gz | 608.1 MB | Direct Zenodo API link |
| GSE73103.tar.gz | tar.gz | 1.38 GB | Direct Zenodo API link |
| GSE77445.tar.gz | tar.gz | 267.0 MB | Direct Zenodo API link |
| GSE77696.tar.gz | tar.gz | 301.2 MB | Direct Zenodo API link |
| GSE79329.tar.gz | tar.gz | 14.8 MB | Direct Zenodo API link |
| GSE79775.tar.gz | tar.gz | 9.0 MB | Direct Zenodo API link |
| GSE80672.tar.gz | tar.gz | 729.8 MB | Direct Zenodo API link |
| GSE81961.tar.gz | tar.gz | 158.3 MB | Direct Zenodo API link |
| GSE84624.tar.gz | tar.gz | 96.5 MB | Direct Zenodo API link |
| GSE87582.tar.gz | tar.gz | 77.4 MB | Direct Zenodo API link |
| GSE87640.tar.gz | tar.gz | 934.4 MB | Direct Zenodo API link |
| GSE89275.tar.gz | tar.gz | 150.7 MB | Direct Zenodo API link |
| GSE93957.tar.gz | tar.gz | 217.9 MB | Direct Zenodo API link |
| GSE97362.tar.gz | tar.gz | 905.9 MB | Direct Zenodo API link |
| GSE98876.tar.gz | tar.gz | 279.8 MB | Direct Zenodo API link |
| GSE99624.tar.gz | tar.gz | 96.5 MB | Direct Zenodo API link |

## Recommended Project Scope

Build a DuckDB database using manually exported or gently fetched MethAgingDB summary tables. The first polished version should focus on:

- Dataset metadata and tissue/species coverage.
- DMS signatures for selected human tissues and aging comparison types.
- DMR signatures for selected tissues.
- Curated gene-set overlays for telomere biology, senescence, stress biology, inflammation, and mitochondrial biology.
- Epigenetic clock catalog metadata.

This scope demonstrates SQL and biological aging knowledge without requiring large raw data files.

## Risks and Limitations

- Query endpoints may change because they are not documented as a stable API.
- DMS/DMR exports may be incomplete if a query hits the 5,000-row interface cap.
- DMS exports do not necessarily include dataset IDs, so some analyses are tissue/species/gene-level rather than dataset-level.
- DMR rows may not include p-values or effect sizes in the public table output.
- Clock metadata are available, but CpG-level clock coefficients were not confirmed.
- The project should be described as exploratory and descriptive.

## Next Steps

1. Export the selected MethAgingDB DMS and DMR subsets from the website or run the optional small API demo importer.
2. Place raw exports in `data/raw/`.
3. Run `scripts/02_clean_data.py` to generate normalized CSVs in `data/processed/`.
4. Run `scripts/03_build_database.py` to build the DuckDB database.
5. Run `scripts/04_export_results.py` to export tables and figures.
6. Review generated outputs before publishing so no pending placeholders are mistaken for completed biological results.

