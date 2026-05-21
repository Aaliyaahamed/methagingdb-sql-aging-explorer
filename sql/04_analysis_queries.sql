-- Example analysis queries for the MethAgingDB SQL Aging Explorer.
-- These are written for DuckDB and assume the views in 03_create_views.sql
-- have already been created.

-- 1. Top 20 genes by number of aging-associated CpG sites.
SELECT
    gene_symbol,
    biological_category,
    aging_cpg_count,
    signature_count,
    tissue_count,
    species_count,
    best_p_value
FROM view_top_aging_genes
WHERE gene_symbol <> 'UNMAPPED'
ORDER BY aging_cpg_count DESC, signature_count DESC, best_p_value ASC
LIMIT 20;

-- 2. Top tissues by number of methylation aging signatures.
SELECT
    species,
    tissue,
    signature_count,
    unique_cpg_count,
    RANK() OVER (PARTITION BY species ORDER BY signature_count DESC) AS tissue_rank_within_species
FROM view_tissue_signature_counts
ORDER BY species, tissue_rank_within_species
LIMIT 20;

-- 3. Telomere-related genes found in aging signatures.
SELECT
    gene_symbol,
    COUNT(DISTINCT cpg_id) AS cpg_count,
    COUNT(*) AS signature_count,
    COUNT(DISTINCT tissue) AS tissue_count,
    MIN(p_value) AS best_p_value
FROM view_telomere_related_signatures
GROUP BY gene_symbol
ORDER BY signature_count DESC, cpg_count DESC;

-- 4. Senescence-related genes found in aging signatures.
SELECT
    gene_symbol,
    COUNT(DISTINCT cpg_id) AS cpg_count,
    COUNT(*) AS signature_count,
    COUNT(DISTINCT tissue) AS tissue_count,
    MIN(p_value) AS best_p_value
FROM view_senescence_related_signatures
GROUP BY gene_symbol
ORDER BY signature_count DESC, cpg_count DESC;

-- 5. Stress biology genes found in aging signatures.
SELECT
    gene_symbol,
    COUNT(DISTINCT cpg_id) AS cpg_count,
    COUNT(*) AS signature_count,
    COUNT(DISTINCT tissue) AS tissue_count,
    MIN(p_value) AS best_p_value
FROM view_stress_biology_signatures
GROUP BY gene_symbol
ORDER BY signature_count DESC, cpg_count DESC;

-- 6. Inflammation-related genes found in aging signatures.
SELECT
    gene_symbol,
    COUNT(DISTINCT cpg_id) AS cpg_count,
    COUNT(*) AS signature_count,
    COUNT(DISTINCT tissue) AS tissue_count,
    MIN(p_value) AS best_p_value
FROM view_inflammation_related_signatures
GROUP BY gene_symbol
ORDER BY signature_count DESC, cpg_count DESC;

-- 7. Mitochondrial biology genes found in aging signatures.
SELECT
    gene_symbol,
    COUNT(DISTINCT cpg_id) AS cpg_count,
    COUNT(*) AS signature_count,
    COUNT(DISTINCT tissue) AS tissue_count,
    MIN(p_value) AS best_p_value
FROM view_mitochondrial_related_signatures
GROUP BY gene_symbol
ORDER BY signature_count DESC, cpg_count DESC;

-- 8. CpGs appearing across multiple datasets, tissues, or analysis types.
WITH cpg_recurrence AS (
    SELECT
        cpg_id,
        COUNT(*) AS signature_count,
        COUNT(DISTINCT COALESCE(dataset_id, 'dataset_not_reported')) AS dataset_count,
        COUNT(DISTINCT tissue) AS tissue_count,
        COUNT(DISTINCT analysis_type) AS analysis_type_count,
        MIN(p_value) AS best_p_value
    FROM methylation_signatures
    GROUP BY cpg_id
)
SELECT
    cpg_id,
    signature_count,
    dataset_count,
    tissue_count,
    analysis_type_count,
    best_p_value,
    RANK() OVER (
        ORDER BY tissue_count DESC, analysis_type_count DESC, signature_count DESC, best_p_value ASC
    ) AS recurrence_rank
FROM cpg_recurrence
WHERE signature_count > 1
ORDER BY recurrence_rank
LIMIT 25;

-- 9. Human versus mouse overlap by gene, if both species are available.
WITH species_gene_counts AS (
    SELECT
        cs.gene_symbol,
        ms.species,
        COUNT(DISTINCT ms.cpg_id) AS cpg_count
    FROM methylation_signatures AS ms
    JOIN cpg_sites AS cs
        ON ms.cpg_id = cs.cpg_id
    WHERE cs.gene_symbol IS NOT NULL
    GROUP BY cs.gene_symbol, ms.species
)
SELECT
    gene_symbol,
    SUM(CASE WHEN species = 'Homo sapiens' THEN cpg_count ELSE 0 END) AS human_cpg_count,
    SUM(CASE WHEN species = 'Mus musculus' THEN cpg_count ELSE 0 END) AS mouse_cpg_count,
    CASE
        WHEN SUM(CASE WHEN species = 'Homo sapiens' THEN cpg_count ELSE 0 END) > 0
         AND SUM(CASE WHEN species = 'Mus musculus' THEN cpg_count ELSE 0 END) > 0
        THEN 'observed_in_both'
        ELSE 'single_species_in_current_subset'
    END AS overlap_status
FROM species_gene_counts
GROUP BY gene_symbol
ORDER BY overlap_status, human_cpg_count DESC, mouse_cpg_count DESC
LIMIT 25;

-- 10. Clock overlap, if optional clock CpG features are available.
SELECT
    clock_name,
    clock_title,
    COUNT(DISTINCT cpg_id) AS overlapping_cpg_count,
    COUNT(DISTINCT gene_symbol) AS overlapping_gene_count,
    COUNT(*) AS overlapping_signature_count
FROM view_clock_overlap
GROUP BY clock_name, clock_title
ORDER BY overlapping_cpg_count DESC, overlapping_signature_count DESC;

-- 11. Missingness summary for key columns.
SELECT
    'methylation_signatures' AS table_name,
    COUNT(*) AS row_count,
    SUM(CASE WHEN dataset_id IS NULL THEN 1 ELSE 0 END) AS missing_dataset_id,
    SUM(CASE WHEN cpg_id IS NULL THEN 1 ELSE 0 END) AS missing_cpg_id,
    SUM(CASE WHEN tissue IS NULL THEN 1 ELSE 0 END) AS missing_tissue,
    SUM(CASE WHEN species IS NULL THEN 1 ELSE 0 END) AS missing_species,
    SUM(CASE WHEN p_value IS NULL THEN 1 ELSE 0 END) AS missing_p_value
FROM methylation_signatures;

-- 12. Dataset metadata summary.
SELECT
    species,
    tissue,
    COUNT(*) AS dataset_count,
    SUM(sample_size) AS total_samples,
    MIN(publication_year) AS earliest_publication_year,
    MAX(publication_year) AS latest_publication_year,
    COUNT(DISTINCT source_dataset_accession) AS gse_count
FROM datasets
GROUP BY species, tissue
ORDER BY species, dataset_count DESC, total_samples DESC;

