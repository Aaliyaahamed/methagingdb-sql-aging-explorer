# Project Plan

## Motivation

DNA methylation is one of the most widely used molecular signals in biological aging research. MethAgingDB brings together aging-related methylation profiles, DMSs, DMRs, gene-centric summaries, and epigenetic clock information, but the information is easier to explore when structured as relational tables.

This project turns a feasible subset of MethAgingDB into a transparent SQL portfolio project that highlights research data engineering, biological aging knowledge, and reproducible analysis.

## Research Question

Which CpG sites, genes, tissues, and species show recurring DNA methylation aging signatures, and how do these signatures relate to telomere biology, cellular senescence, stress biology, inflammation, mitochondrial biology, and epigenetic clocks?

## Project Scope

The project is scoped for a 2-3 weekend portfolio build.

In scope:

- Dataset metadata from MethAgingDB.
- Public DMS and DMR query exports from the MethAgingDB web interface.
- Gene-centric summaries for selected aging-relevant genes.
- Epigenetic clock catalog metadata.
- Optional clock CpG overlap if a documented coefficient table is supplied.
- DuckDB database, SQL views, analysis queries, and portfolio website.

Out of scope:

- Importing all 31 GB of Zenodo methylation matrices.
- Recomputing DMSs/DMRs from raw methylation data.
- Building or validating a new epigenetic clock.
- Making causal claims from cross-sectional summary tables.

## Final Outputs

- Clean DuckDB relational database.
- SQL schema, cleaning scripts, reusable views, and example analysis queries.
- Exported result tables for top genes, tissue counts, and biological pathway subsets.
- Optional simple figures from generated tables.
- Static academic website and copy-ready portfolio snippet.

## Weekend Timeline

### Weekend 1: Data and Schema

- Confirm data source feasibility.
- Export or import a small MethAgingDB subset.
- Build normalized tables for datasets, CpG sites, signatures, genes, gene sets, and clocks.
- Write schema documentation and data dictionary.

### Weekend 2: SQL Analysis

- Build DuckDB database.
- Create views for gene rankings, tissue counts, and biological categories.
- Write documented analysis queries using joins, CTEs, `CASE WHEN`, ranking, and window functions.
- Export result tables.

### Weekend 3: Portfolio Polish

- Add website summary page.
- Add schema and pipeline diagrams.
- Review limitations and reproducibility notes.
- Check that no raw data or large databases are committed.
- Publish to GitHub and link from academic website.

