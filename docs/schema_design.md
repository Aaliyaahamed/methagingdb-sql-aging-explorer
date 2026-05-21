# Schema Design

## Overview

The schema is designed to support a portfolio-scale SQL explorer of MethAgingDB metadata and aging-associated methylation signatures. It separates study-level metadata, CpG annotations, DMS-style signatures, DMR-style regions, biological gene categories, and epigenetic clock metadata.

## Tables

### `datasets`

Primary key: `dataset_id`

Stores study-level MethAgingDB metadata, including source accession, species, tissue, sample size, disease context, publication year, and age range.

### `cpg_sites`

Primary key: `cpg_id`

Stores CpG-level annotation such as chromosome, genomic position, nearest gene symbol, genomic context, and CpG island context. Not all MethAgingDB exports provide full annotation, so some columns may be null.

### `methylation_signatures`

Primary key: `signature_id`

Foreign keys:

- `dataset_id` -> `datasets.dataset_id`
- `cpg_id` -> `cpg_sites.cpg_id`

Stores DMS-like aging-associated CpG signatures. In MethAgingDB query exports, DMS rows include CpG ID, tissue, species, gene, chromosome, position, effect estimate, p-value, and comparison type.

### `differential_regions`

Primary key: `region_signature_id`

Foreign key:

- `dataset_id` -> `datasets.dataset_id`

Stores DMR-like aging-associated regions, including genomic interval, nearest gene, tissue, species, width, and DMR type.

### `genes`

Primary key: `gene_symbol`

Stores curated aging-relevant genes and optional observed gene metadata. The seed rows focus on telomere biology, senescence, stress biology, inflammation, and mitochondrial biology.

### `gene_sets`

Composite key: `gene_symbol`, `category`

Stores many-to-many gene category assignments. This supports pathway-style queries without overloading the `genes` table.

### `epigenetic_clocks`

Primary key: `clock_name`

Stores the MethAgingDB epigenetic clock catalog, including clock/tool name, omics type, resolution, journal, year, and URL.

### `epigenetic_clock_features`

Composite key: `clock_name`, `cpg_id`

Foreign keys:

- `clock_name` -> `epigenetic_clocks.clock_name`
- `cpg_id` -> `cpg_sites.cpg_id`

Stores optional CpG-level clock features if a documented coefficient table is supplied. The feasibility check found clock catalog metadata, but did not confirm a public bulk clock CpG coefficient file.

## Relationships

- One dataset can contribute many methylation signatures.
- One CpG site can appear in many signatures across tissues, species, datasets, or analysis types.
- One gene can be linked to many CpG sites and DMRs.
- One gene can belong to multiple biological categories through `gene_sets`.
- One epigenetic clock can include many CpG features if coefficient data are available.
- Clock overlap is calculated by joining `methylation_signatures` to `epigenetic_clock_features` through `cpg_id`.

## Rationale

This design prioritizes transparency and beginner-friendly SQL. The schema supports core portfolio skills: normalization, joins, CTEs, aggregations, views, ranking, and feature-table construction. It also avoids overclaiming by keeping epigenetic clock metadata separate from CpG-level clock coefficients unless those coefficients are explicitly supplied.

