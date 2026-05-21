-- MethAgingDB SQL Aging Explorer
-- DuckDB schema for a portfolio-scale DNA methylation aging database.

DROP TABLE IF EXISTS epigenetic_clock_features;
DROP TABLE IF EXISTS epigenetic_clocks;
DROP TABLE IF EXISTS differential_regions;
DROP TABLE IF EXISTS methylation_signatures;
DROP TABLE IF EXISTS cpg_sites;
DROP TABLE IF EXISTS gene_sets;
DROP TABLE IF EXISTS genes;
DROP TABLE IF EXISTS datasets;

-- Study-level metadata from MethAgingDB.
CREATE TABLE datasets (
    dataset_id VARCHAR PRIMARY KEY,
    source_name VARCHAR,
    source_dataset_accession VARCHAR,
    species VARCHAR,
    tissue VARCHAR,
    sample_size INTEGER,
    platform VARCHAR,
    age_range VARCHAR,
    disease_context VARCHAR,
    study_title VARCHAR,
    publication_or_accession VARCHAR,
    publication_url VARCHAR,
    publication_year INTEGER,
    source_file VARCHAR,
    imported_at TIMESTAMP DEFAULT current_timestamp
);

-- CpG probe annotations. Some fields may be null when public exports provide
-- only CpG ID, chromosome, position, and nearest gene.
CREATE TABLE cpg_sites (
    cpg_id VARCHAR PRIMARY KEY,
    chromosome VARCHAR,
    position BIGINT,
    gene_symbol VARCHAR,
    genomic_context VARCHAR,
    island_context VARCHAR,
    source_file VARCHAR
);

-- Curated and observed genes relevant to biological aging themes.
CREATE TABLE genes (
    gene_symbol VARCHAR PRIMARY KEY,
    gene_name VARCHAR,
    biological_category VARCHAR,
    relevance_to_aging VARCHAR
);

-- Many-to-many gene category assignments.
CREATE TABLE gene_sets (
    gene_symbol VARCHAR,
    category VARCHAR,
    notes VARCHAR,
    PRIMARY KEY (gene_symbol, category),
    FOREIGN KEY (gene_symbol) REFERENCES genes(gene_symbol)
);

-- DMS-style CpG signatures associated with aging comparisons.
CREATE TABLE methylation_signatures (
    signature_id VARCHAR PRIMARY KEY,
    dataset_id VARCHAR,
    cpg_id VARCHAR NOT NULL,
    tissue VARCHAR,
    species VARCHAR,
    direction_with_age VARCHAR,
    effect_size DOUBLE,
    p_value DOUBLE,
    adjusted_p_value DOUBLE,
    analysis_type VARCHAR,
    source_file VARCHAR,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id),
    FOREIGN KEY (cpg_id) REFERENCES cpg_sites(cpg_id)
);

-- DMR-style genomic regions associated with aging comparisons.
CREATE TABLE differential_regions (
    region_signature_id VARCHAR PRIMARY KEY,
    dataset_id VARCHAR,
    region_id VARCHAR,
    chromosome VARCHAR,
    start_position BIGINT,
    end_position BIGINT,
    width BIGINT,
    gene_symbol VARCHAR,
    tissue VARCHAR,
    species VARCHAR,
    dmr_type VARCHAR,
    source_file VARCHAR,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
);

-- Epigenetic clock catalog metadata from MethAgingDB.
CREATE TABLE epigenetic_clocks (
    clock_name VARCHAR PRIMARY KEY,
    title VARCHAR,
    journal VARCHAR,
    omics VARCHAR,
    resolution VARCHAR,
    publication_year INTEGER,
    source_url VARCHAR,
    source_file VARCHAR
);

-- Optional CpG-level clock coefficients. This table remains empty unless a
-- documented public coefficient table is supplied.
CREATE TABLE epigenetic_clock_features (
    clock_name VARCHAR,
    cpg_id VARCHAR,
    coefficient DOUBLE,
    clock_type VARCHAR,
    source VARCHAR,
    PRIMARY KEY (clock_name, cpg_id),
    FOREIGN KEY (clock_name) REFERENCES epigenetic_clocks(clock_name),
    FOREIGN KEY (cpg_id) REFERENCES cpg_sites(cpg_id)
);

INSERT INTO genes (gene_symbol, gene_name, biological_category, relevance_to_aging) VALUES
('TERT', 'Telomerase reverse transcriptase', 'telomere biology', 'Maintains telomere length through telomerase activity.'),
('TERC', 'Telomerase RNA component', 'telomere biology', 'RNA template component of telomerase.'),
('TERF1', 'Telomeric repeat binding factor 1', 'telomere biology', 'Shelterin complex component involved in telomere protection.'),
('TERF2', 'Telomeric repeat binding factor 2', 'telomere biology', 'Shelterin complex component involved in telomere protection.'),
('POT1', 'Protection of telomeres 1', 'telomere biology', 'Binds telomeric single-stranded DNA and protects chromosome ends.'),
('TINF2', 'TERF1 interacting nuclear factor 2', 'telomere biology', 'Shelterin component linked to telomere maintenance.'),
('ACD', 'Adrenocortical dysplasia homolog', 'telomere biology', 'Shelterin-associated gene also known as TPP1.'),
('DKC1', 'Dyskerin pseudouridine synthase 1', 'telomere biology', 'Telomerase ribonucleoprotein stability and telomere biology.'),
('CDKN2A', 'Cyclin dependent kinase inhibitor 2A', 'cellular senescence', 'Canonical senescence marker involved in cell-cycle arrest.'),
('CDKN1A', 'Cyclin dependent kinase inhibitor 1A', 'cellular senescence', 'p21 cell-cycle arrest gene downstream of stress signaling.'),
('TP53', 'Tumor protein p53', 'cellular senescence', 'Stress response regulator involved in senescence and genome stability.'),
('LMNB1', 'Lamin B1', 'cellular senescence', 'Lamin B1 loss is associated with cellular senescence.'),
('FKBP5', 'FKBP prolyl isomerase 5', 'stress biology / HPA axis', 'Stress-responsive glucocorticoid signaling regulator.'),
('NR3C1', 'Nuclear receptor subfamily 3 group C member 1', 'stress biology / HPA axis', 'Glucocorticoid receptor gene involved in HPA-axis regulation.'),
('CRH', 'Corticotropin releasing hormone', 'stress biology / HPA axis', 'Central regulator of HPA-axis stress response.'),
('CRHR1', 'Corticotropin releasing hormone receptor 1', 'stress biology / HPA axis', 'Receptor mediating CRH stress signaling.'),
('IL6', 'Interleukin 6', 'inflammation', 'Pro-inflammatory cytokine linked to inflammaging.'),
('TNF', 'Tumor necrosis factor', 'inflammation', 'Pro-inflammatory cytokine linked to immune aging.'),
('CRP', 'C-reactive protein', 'inflammation', 'Systemic inflammation marker.'),
('NFKB1', 'Nuclear factor kappa B subunit 1', 'inflammation', 'Inflammatory transcription factor pathway component.'),
('TFAM', 'Transcription factor A, mitochondrial', 'mitochondrial biology', 'Mitochondrial DNA maintenance and transcription.'),
('POLG', 'DNA polymerase gamma catalytic subunit', 'mitochondrial biology', 'Mitochondrial DNA replication and repair.'),
('MTOR', 'Mechanistic target of rapamycin kinase', 'mitochondrial biology', 'Nutrient-sensing pathway relevant to aging biology.'),
('SIRT1', 'Sirtuin 1', 'mitochondrial biology', 'Metabolic and stress-response deacetylase linked to aging biology.');

INSERT INTO gene_sets (gene_symbol, category, notes) VALUES
('TERT', 'telomere biology', 'Telomerase catalytic subunit.'),
('TERC', 'telomere biology', 'Telomerase RNA component.'),
('TERF1', 'telomere biology', 'Shelterin complex.'),
('TERF2', 'telomere biology', 'Shelterin complex.'),
('POT1', 'telomere biology', 'Telomere end protection.'),
('TINF2', 'telomere biology', 'Shelterin complex.'),
('ACD', 'telomere biology', 'TPP1 shelterin-associated gene.'),
('DKC1', 'telomere biology', 'Telomerase stability.'),
('CDKN2A', 'cellular senescence', 'p16 senescence marker.'),
('CDKN1A', 'cellular senescence', 'p21 cell-cycle arrest.'),
('TP53', 'cellular senescence', 'Stress response and senescence.'),
('LMNB1', 'cellular senescence', 'Senescence-associated nuclear lamina change.'),
('FKBP5', 'stress biology / HPA axis', 'Glucocorticoid stress response.'),
('NR3C1', 'stress biology / HPA axis', 'Glucocorticoid receptor.'),
('CRH', 'stress biology / HPA axis', 'HPA-axis hormone.'),
('CRHR1', 'stress biology / HPA axis', 'CRH receptor.'),
('IL6', 'inflammation', 'Inflammaging cytokine.'),
('TNF', 'inflammation', 'Inflammatory cytokine.'),
('CRP', 'inflammation', 'Systemic inflammatory marker.'),
('NFKB1', 'inflammation', 'Inflammatory transcription pathway.'),
('TFAM', 'mitochondrial biology', 'Mitochondrial DNA regulation.'),
('POLG', 'mitochondrial biology', 'Mitochondrial DNA polymerase.'),
('MTOR', 'mitochondrial biology', 'Nutrient sensing and aging.'),
('SIRT1', 'mitochondrial biology', 'Metabolic stress response.');

