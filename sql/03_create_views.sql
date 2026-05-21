-- Reusable analysis views.

CREATE OR REPLACE VIEW view_top_aging_genes AS
SELECT
    COALESCE(cs.gene_symbol, 'UNMAPPED') AS gene_symbol,
    g.biological_category,
    COUNT(DISTINCT ms.cpg_id) AS aging_cpg_count,
    COUNT(*) AS signature_count,
    COUNT(DISTINCT ms.tissue) AS tissue_count,
    COUNT(DISTINCT ms.species) AS species_count,
    MIN(ms.p_value) AS best_p_value
FROM methylation_signatures AS ms
LEFT JOIN cpg_sites AS cs
    ON ms.cpg_id = cs.cpg_id
LEFT JOIN genes AS g
    ON cs.gene_symbol = g.gene_symbol
GROUP BY
    COALESCE(cs.gene_symbol, 'UNMAPPED'),
    g.biological_category;

CREATE OR REPLACE VIEW view_tissue_signature_counts AS
SELECT
    species,
    tissue,
    COUNT(*) AS signature_count,
    COUNT(DISTINCT cpg_id) AS unique_cpg_count,
    COUNT(DISTINCT analysis_type) AS analysis_type_count
FROM methylation_signatures
GROUP BY species, tissue;

CREATE OR REPLACE VIEW view_telomere_related_signatures AS
SELECT
    ms.*,
    cs.gene_symbol,
    gs.category,
    gs.notes
FROM methylation_signatures AS ms
JOIN cpg_sites AS cs
    ON ms.cpg_id = cs.cpg_id
JOIN gene_sets AS gs
    ON cs.gene_symbol = gs.gene_symbol
WHERE gs.category = 'telomere biology';

CREATE OR REPLACE VIEW view_senescence_related_signatures AS
SELECT
    ms.*,
    cs.gene_symbol,
    gs.category,
    gs.notes
FROM methylation_signatures AS ms
JOIN cpg_sites AS cs
    ON ms.cpg_id = cs.cpg_id
JOIN gene_sets AS gs
    ON cs.gene_symbol = gs.gene_symbol
WHERE gs.category = 'cellular senescence';

CREATE OR REPLACE VIEW view_stress_biology_signatures AS
SELECT
    ms.*,
    cs.gene_symbol,
    gs.category,
    gs.notes
FROM methylation_signatures AS ms
JOIN cpg_sites AS cs
    ON ms.cpg_id = cs.cpg_id
JOIN gene_sets AS gs
    ON cs.gene_symbol = gs.gene_symbol
WHERE gs.category = 'stress biology / HPA axis';

CREATE OR REPLACE VIEW view_inflammation_related_signatures AS
SELECT
    ms.*,
    cs.gene_symbol,
    gs.category,
    gs.notes
FROM methylation_signatures AS ms
JOIN cpg_sites AS cs
    ON ms.cpg_id = cs.cpg_id
JOIN gene_sets AS gs
    ON cs.gene_symbol = gs.gene_symbol
WHERE gs.category = 'inflammation';

CREATE OR REPLACE VIEW view_mitochondrial_related_signatures AS
SELECT
    ms.*,
    cs.gene_symbol,
    gs.category,
    gs.notes
FROM methylation_signatures AS ms
JOIN cpg_sites AS cs
    ON ms.cpg_id = cs.cpg_id
JOIN gene_sets AS gs
    ON cs.gene_symbol = gs.gene_symbol
WHERE gs.category = 'mitochondrial biology';

CREATE OR REPLACE VIEW view_clock_overlap AS
SELECT
    ms.signature_id,
    ms.cpg_id,
    cs.gene_symbol,
    ms.tissue,
    ms.species,
    ms.effect_size,
    ms.p_value,
    ecf.clock_name,
    ecf.coefficient,
    ecf.clock_type,
    ec.title AS clock_title
FROM methylation_signatures AS ms
JOIN epigenetic_clock_features AS ecf
    ON ms.cpg_id = ecf.cpg_id
LEFT JOIN cpg_sites AS cs
    ON ms.cpg_id = cs.cpg_id
LEFT JOIN epigenetic_clocks AS ec
    ON ecf.clock_name = ec.clock_name;

CREATE OR REPLACE VIEW view_gene_category_summary AS
SELECT
    gs.category,
    COUNT(DISTINCT gs.gene_symbol) AS curated_gene_count,
    COUNT(DISTINCT ms.cpg_id) AS observed_cpg_count,
    COUNT(ms.signature_id) AS observed_signature_count
FROM gene_sets AS gs
LEFT JOIN cpg_sites AS cs
    ON gs.gene_symbol = cs.gene_symbol
LEFT JOIN methylation_signatures AS ms
    ON cs.cpg_id = ms.cpg_id
GROUP BY gs.category;

