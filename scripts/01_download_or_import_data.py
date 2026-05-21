"""Check local MethAgingDB inputs or fetch a small public demo subset.

This script is intentionally conservative. By default it does not download
data. Use --api-demo to fetch a small set of public JSON endpoints used by the
MethAgingDB web interface.
"""

from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path
from typing import Any

warnings.filterwarnings("ignore", message="urllib3 v2 only supports OpenSSL.*")

import requests
from requests import RequestException

try:
    from urllib3.exceptions import NotOpenSSLWarning

    warnings.filterwarnings("ignore", category=NotOpenSSLWarning)
except Exception:
    pass


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

EXPECTED_FILES = [
    "methagingdb_querydata.json",
    "methagingdb_dms_export.json",
    "methagingdb_dmr_export.json",
    "methagingdb_epigenetic_clocks.json",
]

DEMO_ENDPOINTS = {
    "methagingdb_querydata.json": {
        "method": "GET",
        "url": "https://methdatabase.biox-nku.cn/querydata.php",
    },
    "methagingdb_epigenetic_clocks.json": {
        "method": "GET",
        "url": "https://methagingdb.biox-nku.cn/query_ECS.php",
    },
    "methagingdb_dms_export.json": {
        "method": "GET",
        "url": (
            "https://methdatabase.biox-nku.cn/queryDMS.php"
            "?selected_tissues=Liver"
            "&selected_sapiens=Homo%20sapiens"
            "&selected_dmp_type=20_40"
        ),
    },
    "methagingdb_dmr_export.json": {
        "method": "GET",
        "url": (
            "https://methdatabase.biox-nku.cn/query_DMR.php"
            "?selected_tissues=Brain"
            "&selected_sapiens=Homo%20sapiens"
        ),
    },
}


def row_count(payload: Any) -> int:
    """Return a best-effort row count from MethAgingDB-style JSON."""
    if isinstance(payload, list):
        return len(payload)
    if isinstance(payload, dict) and isinstance(payload.get("data"), list):
        return len(payload["data"])
    return 0


def fetch_json(url: str, method: str = "GET") -> Any:
    """Fetch a public JSON endpoint with a short timeout."""
    if method.upper() == "POST":
        response = requests.post(url, timeout=60)
    else:
        response = requests.get(url, timeout=60)
    response.raise_for_status()
    return response.json()


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def check_expected_files() -> None:
    print("Checking local raw data folder:")
    print(f"  {RAW_DIR}")
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    found_any = False
    for filename in EXPECTED_FILES:
        path = RAW_DIR / filename
        status = "found" if path.exists() else "missing"
        print(f"  - {filename}: {status}")
        found_any = found_any or path.exists()

    csv_candidates = sorted(RAW_DIR.glob("*.csv"))
    if csv_candidates:
        found_any = True
        print("\nCSV files available for manual import:")
        for path in csv_candidates:
            print(f"  - {path.name}")

    if not found_any:
        print("\nNo raw input files were found yet.")
        print("Manual options:")
        print("  1. Visit https://methagingdb.biox-nku.cn/")
        print("  2. Export filtered DMS, DMR, dataset, or clock tables as CSV.")
        print("  3. Place those files in data/raw/.")
        print("\nSmall demo option:")
        print("  python scripts/01_download_or_import_data.py --api-demo")


def fetch_demo_subset() -> None:
    print("Fetching a small public MethAgingDB demo subset.")
    print("This does not download the 31 GB Zenodo archive.")
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    successful_downloads = 0
    for filename, config in DEMO_ENDPOINTS.items():
        target = RAW_DIR / filename
        print(f"  - Fetching {filename}")
        try:
            payload = fetch_json(config["url"], config["method"])
        except RequestException as exc:
            print(f"    could not fetch {filename}: {exc}")
            print("    skipping this endpoint; you can manually export the table instead")
            continue
        write_json(target, payload)
        successful_downloads += 1
        print(f"    wrote {target.relative_to(PROJECT_ROOT)} ({row_count(payload)} rows)")

    if successful_downloads:
        print("\nNext step:")
        print("  python scripts/02_clean_data.py")
    else:
        print("\nNo demo files were downloaded.")
        print("Manual option: export CSV files from https://methagingdb.biox-nku.cn/")
        print("and place them in data/raw/.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--api-demo",
        action="store_true",
        help="Fetch a small public MethAgingDB demo subset used by the website.",
    )
    args = parser.parse_args()

    if args.api_demo:
        fetch_demo_subset()
    else:
        check_expected_files()


if __name__ == "__main__":
    main()
