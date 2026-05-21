# Data Dictionary

## `datasets`

| Column | Type | Meaning |
|---|---:|---|
| `dataset_id` | VARCHAR | MethAgingDB dataset identifier, such as `MADB202410001`. |
| `source_name` | VARCHAR | Data source name, usually `MethAgingDB`. |
| `source_dataset_accession` | VARCHAR | Source accession such as a GEO `GSE` identifier. |
| `species` | VARCHAR | Organism name, standardized when possible. |
| `tissue` | VARCHAR | Tissue or sample type. |
| `sample_size` | INTEGER | Number of methylation profiles in the dataset. |
| `platform` | VARCHAR | Assay platform if available. |
| `age_range` | VARCHAR | Reported chronological age range. |
| `disease_context` | VARCHAR | Disease or condition context, if reported. |
| `study_title` | VARCHAR | Publication or study title. |
| `publication_or_accession` | VARCHAR | Citation, DOI, or accession identifier. |
| `publication_url` | VARCHAR | URL to study or publication. |
| `publication_year` | INTEGER | Study publication year. |
| `source_file` | VARCHAR | Local source file used for import. |
| `imported_at` | TIMESTAMP | Database import timestamp. |

## `cpg_sites`

| Column | Type | Meaning |
|---|---:|---|
| `cpg_id` | VARCHAR | CpG probe ID, usually an Illumina `cg` identifier. |
| `chromosome` | VARCHAR | Chromosome label. |
| `position` | BIGINT | Genomic coordinate when available. |
| `gene_symbol` | VARCHAR | Nearest or annotated gene symbol. |
| `genomic_context` | VARCHAR | Gene-region annotation if available. |
| `island_context` | VARCHAR | CpG island, shore, shelf, or open-sea context if available. |
| `source_file` | VARCHAR | Local source file used for import. |

## `methylation_signatures`

| Column | Type | Meaning |
|---|---:|---|
| `signature_id` | VARCHAR | Stable row identifier generated during cleaning. |
| `dataset_id` | VARCHAR | Optional dataset identifier. MethAgingDB DMS exports may not include it. |
| `cpg_id` | VARCHAR | CpG probe ID. |
| `tissue` | VARCHAR | Tissue where the signature was reported. |
| `species` | VARCHAR | Species where the signature was reported. |
| `direction_with_age` | VARCHAR | Direction inferred from effect size when available. |
| `effect_size` | DOUBLE | Reported effect estimate, often `logFC` from DMS output. |
| `p_value` | DOUBLE | Reported p-value. |
| `adjusted_p_value` | DOUBLE | Multiple-testing adjusted p-value if available. |
| `analysis_type` | VARCHAR | Comparison type such as `YoungvsOld`, `20_40`, or `Continuous`. |
| `source_file` | VARCHAR | Local source file used for import. |

## `differential_regions`

| Column | Type | Meaning |
|---|---:|---|
| `region_signature_id` | VARCHAR | Stable DMR row identifier generated during cleaning. |
| `dataset_id` | VARCHAR | Optional dataset identifier. |
| `region_id` | VARCHAR | Region identifier from MethAgingDB export. |
| `chromosome` | VARCHAR | Chromosome label. |
| `start_position` | BIGINT | Start coordinate. |
| `end_position` | BIGINT | End coordinate. |
| `width` | BIGINT | Region width in base pairs. |
| `gene_symbol` | VARCHAR | Nearest gene symbol. |
| `tissue` | VARCHAR | Tissue where the DMR was reported. |
| `species` | VARCHAR | Species where the DMR was reported. |
| `dmr_type` | VARCHAR | DMR comparison or methylation direction category. |
| `source_file` | VARCHAR | Local source file used for import. |

## `genes`

| Column | Type | Meaning |
|---|---:|---|
| `gene_symbol` | VARCHAR | Official or commonly used gene symbol. |
| `gene_name` | VARCHAR | Descriptive gene name if curated. |
| `biological_category` | VARCHAR | Primary aging-relevant category. |
| `relevance_to_aging` | VARCHAR | Short biological interpretation for portfolio context. |

## `gene_sets`

| Column | Type | Meaning |
|---|---:|---|
| `gene_symbol` | VARCHAR | Gene symbol. |
| `category` | VARCHAR | Biological category such as telomere biology or inflammation. |
| `notes` | VARCHAR | Short note explaining why the gene is included. |

## `epigenetic_clocks`

| Column | Type | Meaning |
|---|---:|---|
| `clock_name` | VARCHAR | Clock or tool name. |
| `title` | VARCHAR | Publication title. |
| `journal` | VARCHAR | Journal name. |
| `omics` | VARCHAR | Omics type, such as methylomics. |
| `resolution` | VARCHAR | Bulk, single-cell, or other resolution category. |
| `publication_year` | INTEGER | Publication year. |
| `source_url` | VARCHAR | URL or DOI for the clock publication. |
| `source_file` | VARCHAR | Local source file used for import. |

## `epigenetic_clock_features`

| Column | Type | Meaning |
|---|---:|---|
| `clock_name` | VARCHAR | Name of the epigenetic clock. |
| `cpg_id` | VARCHAR | CpG probe included in the clock. |
| `coefficient` | DOUBLE | Clock model coefficient if available. |
| `clock_type` | VARCHAR | Clock category such as chronological age or mortality risk. |
| `source` | VARCHAR | Source of the coefficient table. |

