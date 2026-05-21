-- Loading examples for DuckDB.
-- The Python build script performs these steps automatically when processed
-- CSV files are present in data/processed/.
--
-- Do not hard-code private local paths. Run commands from the repository root.

-- Example:
-- COPY datasets
-- FROM 'data/processed/datasets.csv'
-- (HEADER, DELIMITER ',');

-- COPY cpg_sites
-- FROM 'data/processed/cpg_sites.csv'
-- (HEADER, DELIMITER ',');

-- COPY methylation_signatures
-- FROM 'data/processed/methylation_signatures.csv'
-- (HEADER, DELIMITER ',');

-- COPY differential_regions
-- FROM 'data/processed/differential_regions.csv'
-- (HEADER, DELIMITER ',');

-- COPY epigenetic_clocks
-- FROM 'data/processed/epigenetic_clocks.csv'
-- (HEADER, DELIMITER ',');

-- COPY epigenetic_clock_features
-- FROM 'data/processed/epigenetic_clock_features.csv'
-- (HEADER, DELIMITER ',');

