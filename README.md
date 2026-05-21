# A SQL Explorer of Tissue-Specific DNA Methylation Aging Signatures

This project uses SQL to transform DNA methylation aging resources into a structured, searchable relational database for exploring aging-associated CpG sites, genes, tissues, species, and biological pathways relevant to telomere biology, cellular senescence, stress biology, inflammation, mitochondrial biology, and epigenetic clocks.

## Why This Project Matters

DNA methylation is central to biological aging research, and epigenetic clocks are built from methylation features at CpG sites. Aging-related methylation datasets are often difficult to navigate because biological metadata, tissue labels, CpG annotations, and study-level context may be spread across websites, scripts, and large matrix files. SQL provides a transparent way to structure, query, and summarize biological aging data for reproducible research.

## Research Question

Which CpG sites, genes, tissues, and species show recurring DNA methylation aging signatures, and how do these signatures relate to telomere biology, cellular senescence, stress biology, inflammation, mitochondrial biology, and epigenetic clocks?

## Dataset

The primary data source is MethAgingDB, a public DNA methylation database for aging biology.

- Database: MethAgingDB
- Website: [https://methagingdb.biox-nku.cn/](https://methagingdb.biox-nku.cn/)
- Publication: Li, S., Tang, S., Ma, H. et al. MethAgingDB: a comprehensive DNA methylation database for aging biology. Scientific Data 12, 1216 (2025). [https://doi.org/10.1038/s41597-025-05538-z](https://doi.org/10.1038/s41597-025-05538-z)
- Zenodo dataset: [https://zenodo.org/records/15714493](https://zenodo.org/records/15714493)
- Analysis code repository: [https://github.com/BioX-NKU/MethAgingDB](https://github.com/BioX-NKU/MethAgingDB)

Feasibility check result: MethAgingDB is feasible for a portfolio-scale SQL project if the scope is limited to small public query exports and selected manually downloaded files. The full Zenodo archive contains 75 dataset `.tar.gz` files totaling about 31 GB, which is too large for a beginner-friendly 2-3 weekend portfolio repository. The website exposes structured tables for dataset metadata, DMSs, DMRs, gene-centric searches, and an epigenetic clock catalog, but the DMS/DMR exports appear to be generated through the JavaScript web interface and are capped for display/export.

Exact files used by this scaffold:

- Dataset metadata export from `querydata.php`, or a manually saved CSV from the MethAgingDB dataset browser.
- DMS filtered export from `queryDMS.php`, or a manually saved CSV from the DMS page.
- DMR filtered export from `query_DMR.php`, or a manually saved CSV from the DMR page.
- Epigenetic clock catalog from `query_ECS.php`, or a manually saved CSV from the Epigenetic Clock Search page.
- Optional clock CpG coefficient table if supplied by the user. No public bulk coefficient file was confirmed during the feasibility check.

Raw data and large downloaded files are not committed to this repository.

## Repository Structure

```text
methagingdb-sql-aging-explorer/
  README.md
  LICENSE
  .gitignore
  requirements.txt
  environment.yml
  data/
    raw/                 # local-only raw downloads or manual exports
    processed/           # regenerated cleaned CSVs
  docs/                  # feasibility, schema, plan, and data dictionary
  sql/                   # schema, cleaning SQL, views, and analysis queries
  scripts/               # import, cleaning, database build, export scripts
  notebooks/             # optional exploratory notebook
  outputs/               # regenerated result tables and figures
  website/               # static academic portfolio page
  website_snippet/       # copy-ready portfolio attachment
  assets/                # schema and pipeline diagrams
```

## SQL Skills Demonstrated

- Relational schema design
- Biological metadata normalization
- Joins
- Common table expressions
- Aggregation
- `CASE WHEN` logic
- Window functions
- Ranking queries
- Views
- Reproducible data cleaning
- Research-style feature-table construction

## Main Outputs

The repository includes small real demo outputs generated from the public API demo subset. These outputs are portfolio-scale examples, not full MethAgingDB findings. When broader MethAgingDB exports are available locally, the pipeline generates:

- Top aging-associated CpG sites
- Top genes with aging-associated methylation signatures
- Tissue-specific aging signatures
- Telomere biology subset
- Senescence subset
- Stress biology subset
- Inflammation subset
- Mitochondrial biology subset
- Epigenetic clock overlap if a clock CpG feature table is supplied
- Website summary page with pending or generated output links

## How To Run

First place manually exported MethAgingDB files in `data/raw/`, or run the optional small API demo importer:

```bash
python scripts/01_download_or_import_data.py --api-demo
python scripts/02_clean_data.py
```

macOS/Linux:

```bash
git clone https://github.com/Aaliyaahamed/methagingdb-sql-aging-explorer.git
cd methagingdb-sql-aging-explorer
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/03_build_database.py
python scripts/04_export_results.py
```

Windows PowerShell:

```powershell
git clone https://github.com/Aaliyaahamed/methagingdb-sql-aging-explorer.git
cd methagingdb-sql-aging-explorer
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/03_build_database.py
python scripts/04_export_results.py
```

The default build creates the DuckDB schema and loads any cleaned processed files that exist. If no MethAgingDB exports have been imported yet, the scripts complete with clear pending-data messages rather than inventing results.

## Limitations

- Portfolio-scale analysis, not a validated epigenetic clock.
- Limited by available MethAgingDB downloads and query exports.
- DMS/DMR web exports appear capped by the public interface.
- Possible tissue imbalance across datasets.
- Cross-study heterogeneity may affect comparisons.
- Platform differences may affect CpG coverage and effect-size comparability.
- Observational and descriptive analysis only.
- Epigenetic clock overlap requires a separate CpG coefficient file; the feasibility check confirmed a clock catalog but not a bulk clock-feature table.

## Author

Aaliya Ahamed  
PhD Student, Biobehavioral Health, Penn State University

Research interests: digital biomarkers, biological aging, telomere biology, DNA methylation, epigenetic clocks, and computational health.
