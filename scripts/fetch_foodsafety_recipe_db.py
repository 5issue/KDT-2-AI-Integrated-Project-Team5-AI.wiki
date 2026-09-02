#!/usr/bin/env python3
"""Fetch the Food Safety Korea COOKRCP01 recipe database.

The API key is read from FOODSAFETY_API_KEY in the process environment first,
then from a local .env file. The key is never printed or written to output.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


SERVICE_ID = "COOKRCP01"
DEFAULT_ENV = Path(__file__).resolve().parents[1] / ".env"
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "inbox" / "cookrcp01_all.json"
DEFAULT_PAGE_SIZE = 1000


def read_dotenv(path: Path) -> dict[str, str]:
    """Read the small KEY=VALUE subset needed by this project."""

    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key] = value
    return values


def get_api_key(env_path: Path) -> str:
    key = os.environ.get("FOODSAFETY_API_KEY", "").strip()
    if not key:
        key = read_dotenv(env_path).get("FOODSAFETY_API_KEY", "").strip()
    if not key:
        raise SystemExit(
            "FOODSAFETY_API_KEY is empty. Set it in the environment or in "
            f"{env_path}."
        )
    return key


def fetch_page(api_key: str, start: int, end: int) -> tuple[int, list[dict[str, Any]]]:
    # Keep the key confined to the request URL; never include this URL in logs.
    url = f"https://openapi.foodsafetykorea.go.kr/api/{api_key}/{SERVICE_ID}/json/{start}/{end}"
    request = Request(url, headers={"User-Agent": "oish-recipe-fetch/1.0"})
    try:
        with urlopen(request, timeout=60) as response:
            payload = json.loads(response.read())
    except HTTPError as exc:
        # Do not print the URL because it contains the API key.
        raise RuntimeError(f"Food Safety Korea API returned HTTP {exc.code}") from exc
    except URLError as exc:
        raise RuntimeError(f"Food Safety Korea API network error: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("Food Safety Korea API returned invalid JSON") from exc

    service = payload.get(SERVICE_ID) if isinstance(payload, dict) else None
    if not isinstance(service, dict):
        raise RuntimeError("Food Safety Korea API response has no COOKRCP01 payload")

    result = service.get("RESULT")
    if isinstance(result, dict) and result.get("RESULT_CD") not in (None, "INFO-000"):
        code = result.get("RESULT_CD", "unknown")
        message = result.get("MSG", "unknown error")
        raise RuntimeError(f"Food Safety Korea API error {code}: {message}")

    try:
        total_count = int(service.get("total_count", 0))
    except (TypeError, ValueError) as exc:
        raise RuntimeError("Food Safety Korea API returned an invalid total_count") from exc

    rows = service.get("row", [])
    if not isinstance(rows, list):
        raise RuntimeError("Food Safety Korea API returned an invalid row payload")
    return total_count, [row for row in rows if isinstance(row, dict)]


def fetch_all(api_key: str, page_size: int) -> tuple[int, list[dict[str, Any]]]:
    total_count, rows = fetch_page(api_key, 1, page_size)
    next_start = page_size + 1
    while next_start <= total_count:
        _, page_rows = fetch_page(api_key, next_start, next_start + page_size - 1)
        rows.extend(page_rows)
        next_start += page_size

    # RCP_SEQ is the stable recipe identifier. Refuse an ambiguous snapshot.
    seen: set[str] = set()
    duplicates: set[str] = set()
    for row in rows:
        seq = str(row.get("RCP_SEQ", "")).strip()
        if seq and seq in seen:
            duplicates.add(seq)
        if seq:
            seen.add(seq)
    if duplicates:
        duplicate_list = ", ".join(sorted(duplicates)[:5])
        raise RuntimeError(f"Duplicate RCP_SEQ values in response: {duplicate_list}")
    return total_count, rows


def write_snapshot(output: Path, total_count: int, rows: list[dict[str, Any]]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    snapshot = {
        "total_count": total_count,
        "fetched": len(rows),
        "row": rows,
    }
    # Atomic replacement prevents a partial API response from becoming the snapshot.
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=output.parent, prefix=f".{output.name}.", suffix=".tmp", delete=False
    ) as handle:
        temporary = Path(handle.name)
        json.dump(snapshot, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    temporary.replace(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-file", type=Path, default=DEFAULT_ENV)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE)
    args = parser.parse_args()
    if not 1 <= args.page_size <= 1000:
        parser.error("--page-size must be between 1 and 1000")

    api_key = get_api_key(args.env_file)
    total_count, rows = fetch_all(api_key, args.page_size)
    if total_count and len(rows) != total_count:
        raise SystemExit(
            f"Incomplete response: API reports {total_count} rows, received {len(rows)}"
        )
    write_snapshot(args.output, total_count, rows)
    print(f"Fetched {len(rows)} recipes from {SERVICE_ID}.")
    print(f"Saved snapshot: {args.output}")
    print(f"Fetched at (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}")


if __name__ == "__main__":
    main()
