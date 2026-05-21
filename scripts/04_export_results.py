"""Export portfolio-ready SQL result tables and simple figures."""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import duckdb
except ModuleNotFoundError:
    print("DuckDB is not installed.")
    print("Install dependencies first: pip install -r requirements.txt")
    sys.exit(1)

try:
    from PIL import Image, ImageDraw, ImageFont
except ModuleNotFoundError:
    Image = None
    ImageDraw = None
    ImageFont = None


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "outputs" / "methagingdb_aging_explorer.duckdb"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"


EXPORT_QUERIES = {
    "top_aging_genes.csv": """
        SELECT *
        FROM view_top_aging_genes
        WHERE gene_symbol <> 'UNMAPPED'
        ORDER BY aging_cpg_count DESC, signature_count DESC, best_p_value ASC
        LIMIT 50
    """,
    "tissue_signature_counts.csv": """
        SELECT *
        FROM view_tissue_signature_counts
        ORDER BY signature_count DESC, unique_cpg_count DESC
    """,
    "telomere_related_signatures.csv": """
        SELECT *
        FROM view_telomere_related_signatures
        ORDER BY p_value ASC NULLS LAST
    """,
    "senescence_related_signatures.csv": """
        SELECT *
        FROM view_senescence_related_signatures
        ORDER BY p_value ASC NULLS LAST
    """,
    "stress_biology_signatures.csv": """
        SELECT *
        FROM view_stress_biology_signatures
        ORDER BY p_value ASC NULLS LAST
    """,
    "inflammation_related_signatures.csv": """
        SELECT *
        FROM view_inflammation_related_signatures
        ORDER BY p_value ASC NULLS LAST
    """,
    "mitochondrial_related_signatures.csv": """
        SELECT *
        FROM view_mitochondrial_related_signatures
        ORDER BY p_value ASC NULLS LAST
    """,
    "clock_overlap.csv": """
        SELECT *
        FROM view_clock_overlap
        ORDER BY clock_name, p_value ASC NULLS LAST
    """,
    "gene_category_summary.csv": """
        SELECT *
        FROM view_gene_category_summary
        ORDER BY observed_signature_count DESC, category
    """,
    "dataset_metadata_summary.csv": """
        SELECT
            species,
            tissue,
            COUNT(*) AS dataset_count,
            SUM(sample_size) AS total_samples,
            MIN(publication_year) AS earliest_publication_year,
            MAX(publication_year) AS latest_publication_year
        FROM datasets
        GROUP BY species, tissue
        ORDER BY species, dataset_count DESC, total_samples DESC
    """,
    "missingness_summary.csv": """
        SELECT
            'methylation_signatures' AS table_name,
            COUNT(*) AS row_count,
            SUM(CASE WHEN dataset_id IS NULL THEN 1 ELSE 0 END) AS missing_dataset_id,
            SUM(CASE WHEN cpg_id IS NULL THEN 1 ELSE 0 END) AS missing_cpg_id,
            SUM(CASE WHEN tissue IS NULL THEN 1 ELSE 0 END) AS missing_tissue,
            SUM(CASE WHEN species IS NULL THEN 1 ELSE 0 END) AS missing_species,
            SUM(CASE WHEN p_value IS NULL THEN 1 ELSE 0 END) AS missing_p_value
        FROM methylation_signatures
    """,
}


def write_pending_note(message: str) -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    note = TABLE_DIR / "PENDING_RESULTS.md"
    note.write_text(message + "\n", encoding="utf-8")
    print(f"wrote {note.relative_to(PROJECT_ROOT)}")


def export_tables(connection: duckdb.DuckDBPyConnection) -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    for filename, query in EXPORT_QUERIES.items():
        df = connection.execute(query).df()
        output = TABLE_DIR / filename
        df.to_csv(output, index=False)
        print(f"exported {output.relative_to(PROJECT_ROOT)} ({len(df)} rows)")


def make_figures(connection: duckdb.DuckDBPyConnection) -> None:
    if Image is None or ImageDraw is None or ImageFont is None:
        print("Pillow is not installed; skipping figures")
        return

    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    top_genes = connection.execute(
        """
        SELECT gene_symbol, signature_count
        FROM view_top_aging_genes
        WHERE gene_symbol <> 'UNMAPPED'
        ORDER BY signature_count DESC
        LIMIT 10
        """
    ).df()
    if not top_genes.empty:
        render_bar_chart(
            top_genes,
            label_col="gene_symbol",
            value_col="signature_count",
            title="Top Aging-Associated Genes",
            output_path=FIGURE_DIR / "top_aging_genes.png",
            color="#4f6f73",
        )
        print("exported outputs/figures/top_aging_genes.png")

    tissue_counts = connection.execute(
        """
        SELECT tissue, SUM(signature_count) AS signature_count
        FROM view_tissue_signature_counts
        GROUP BY tissue
        ORDER BY signature_count DESC
        LIMIT 10
        """
    ).df()
    if not tissue_counts.empty:
        render_bar_chart(
            tissue_counts,
            label_col="tissue",
            value_col="signature_count",
            title="Tissue-Specific Aging Signatures",
            output_path=FIGURE_DIR / "tissue_signature_counts.png",
            color="#6b5b73",
        )
        print("exported outputs/figures/tissue_signature_counts.png")


def render_bar_chart(df, label_col: str, value_col: str, title: str, output_path: Path, color: str) -> None:
    """Create a small horizontal bar chart without a heavyweight plotting stack."""
    df = df.sort_values(value_col, ascending=True).tail(10)
    width = 900
    height = 120 + 42 * len(df)
    margin_left = 210
    margin_right = 70
    bar_height = 24
    image = Image.new("RGB", (width, height), "#ffffff")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 15)
        title_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
        title_font = ImageFont.load_default()

    draw.text((32, 28), title, fill="#1c1d1f", font=title_font)
    max_value = max(float(df[value_col].max()), 1.0)
    plot_width = width - margin_left - margin_right

    for idx, (_, row) in enumerate(df.iterrows()):
        y = 82 + idx * 42
        label = str(row[label_col])[:24]
        value = float(row[value_col])
        bar_width = int((value / max_value) * plot_width)
        draw.text((32, y + 4), label, fill="#1c1d1f", font=font)
        draw.rectangle((margin_left, y, margin_left + bar_width, y + bar_height), fill=color)
        draw.text((margin_left + bar_width + 8, y + 4), str(int(value)), fill="#1c1d1f", font=font)

    image.save(output_path)


def main() -> None:
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH.relative_to(PROJECT_ROOT)}")
        print("Run: python scripts/03_build_database.py")
        return

    connection = duckdb.connect(str(DB_PATH), read_only=True)
    signature_count = connection.execute("SELECT COUNT(*) FROM methylation_signatures").fetchone()[0]
    if signature_count == 0:
        write_pending_note(
            "No methylation signatures have been loaded yet. "
            "Import MethAgingDB DMS/DMR exports and rebuild the database before interpreting results."
        )

    export_tables(connection)
    if signature_count > 0:
        make_figures(connection)
    else:
        print("No signatures loaded; skipping figures.")

    connection.close()


if __name__ == "__main__":
    main()
