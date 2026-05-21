-- Post-load cleaning and standardization for DuckDB.

UPDATE datasets
SET
    source_name = COALESCE(NULLIF(TRIM(source_name), ''), 'MethAgingDB'),
    species = CASE
        WHEN lower(TRIM(species)) IN ('human', 'homo sapiens', 'homo_sapiens') THEN 'Homo sapiens'
        WHEN lower(TRIM(species)) IN ('mouse', 'mus musculus', 'mus_musculus') THEN 'Mus musculus'
        WHEN lower(TRIM(species)) IN ('rat', 'rattus norvegicus', 'rattus_norvegicus') THEN 'Rattus norvegicus'
        WHEN lower(TRIM(species)) IN ('zebrafish', 'danio rerio', 'danio_rerio') THEN 'Danio rerio'
        ELSE NULLIF(TRIM(species), '')
    END,
    tissue = CASE
        WHEN lower(TRIM(tissue)) IN ('whole blood', 'blood') THEN 'Blood'
        WHEN lower(TRIM(tissue)) LIKE '%brain%' THEN 'Brain'
        WHEN lower(TRIM(tissue)) LIKE '%liver%' THEN 'Liver'
        WHEN lower(TRIM(tissue)) LIKE '%skin%' THEN 'Skin'
        WHEN lower(TRIM(tissue)) LIKE '%muscle%' THEN 'Muscle'
        ELSE NULLIF(TRIM(tissue), '')
    END;

UPDATE cpg_sites
SET
    chromosome = CASE
        WHEN lower(TRIM(chromosome)) LIKE 'chr%' THEN substr(TRIM(chromosome), 4)
        ELSE NULLIF(TRIM(chromosome), '')
    END,
    gene_symbol = upper(NULLIF(TRIM(gene_symbol), '')),
    genomic_context = NULLIF(TRIM(genomic_context), ''),
    island_context = NULLIF(TRIM(island_context), '');

UPDATE methylation_signatures
SET
    species = CASE
        WHEN lower(TRIM(species)) IN ('human', 'homo sapiens', 'homo_sapiens') THEN 'Homo sapiens'
        WHEN lower(TRIM(species)) IN ('mouse', 'mus musculus', 'mus_musculus') THEN 'Mus musculus'
        ELSE NULLIF(TRIM(species), '')
    END,
    tissue = CASE
        WHEN lower(TRIM(tissue)) IN ('whole blood', 'blood') THEN 'Blood'
        WHEN lower(TRIM(tissue)) LIKE '%brain%' THEN 'Brain'
        WHEN lower(TRIM(tissue)) LIKE '%liver%' THEN 'Liver'
        WHEN lower(TRIM(tissue)) LIKE '%skin%' THEN 'Skin'
        WHEN lower(TRIM(tissue)) LIKE '%muscle%' THEN 'Muscle'
        ELSE NULLIF(TRIM(tissue), '')
    END,
    direction_with_age = CASE
        WHEN effect_size > 0 THEN 'hypermethylated_with_age'
        WHEN effect_size < 0 THEN 'hypomethylated_with_age'
        ELSE COALESCE(NULLIF(direction_with_age, ''), 'not_reported')
    END,
    analysis_type = NULLIF(TRIM(analysis_type), '');

UPDATE differential_regions
SET
    chromosome = CASE
        WHEN lower(TRIM(chromosome)) LIKE 'chr%' THEN substr(TRIM(chromosome), 4)
        ELSE NULLIF(TRIM(chromosome), '')
    END,
    gene_symbol = upper(NULLIF(TRIM(gene_symbol), '')),
    species = CASE
        WHEN lower(TRIM(species)) IN ('human', 'homo sapiens', 'homo_sapiens') THEN 'Homo sapiens'
        WHEN lower(TRIM(species)) IN ('mouse', 'mus musculus', 'mus_musculus') THEN 'Mus musculus'
        WHEN lower(TRIM(species)) IN ('rat', 'rattus norvegicus', 'rattus_norvegicus') THEN 'Rattus norvegicus'
        WHEN lower(TRIM(species)) IN ('zebrafish', 'danio rerio', 'danio_rerio') THEN 'Danio rerio'
        ELSE NULLIF(TRIM(species), '')
    END,
    tissue = CASE
        WHEN lower(TRIM(tissue)) IN ('whole blood', 'blood') THEN 'Blood'
        WHEN lower(TRIM(tissue)) LIKE '%brain%' THEN 'Brain'
        WHEN lower(TRIM(tissue)) LIKE '%liver%' THEN 'Liver'
        WHEN lower(TRIM(tissue)) LIKE '%skin%' THEN 'Skin'
        WHEN lower(TRIM(tissue)) LIKE '%muscle%' THEN 'Muscle'
        ELSE NULLIF(TRIM(tissue), '')
    END,
    dmr_type = NULLIF(TRIM(dmr_type), '');

