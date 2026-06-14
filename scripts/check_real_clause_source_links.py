"""Mechanically check source URL reachability for real-clause review.

Reachability is not legal-text verification. This script records only minimal
HTTP metadata needed to help reviewers prioritize manual source checks.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REVIEW_FILE = REPO_ROOT / "annotation" / "real_clause_source_review_working.csv"
DEFAULT_RESULTS_DIR = REPO_ROOT / "results" / "real_clause_review"
USER_AGENT = "Priority9RealClauseReview/1.0 (+source reachability metadata only)"


def read_urls(path: Path) -> list[tuple[str, str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    urls: list[tuple[str, str, str]] = []
    for row in rows:
        urls.append((row["id"], "A", row["source_url_a"]))
        urls.append((row["id"], "B", row["source_url_b"]))
    return urls


def status_from_http_error(code: int) -> str:
    if code in {401, 403}:
        return "access_blocked"
    if code == 407:
        return "login_required"
    if code == 404:
        return "unreachable"
    return "error"


def response_status(url: str, final_url: str) -> str:
    return "redirected" if final_url.rstrip("/") != url.rstrip("/") else "reachable"


def check_url(url: str, timeout: float, retries: int, backoff: float) -> dict[str, str | int | bool]:
    last_error = ""
    for attempt in range(retries + 1):
        try:
            request = Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
            with urlopen(request, timeout=timeout) as response:
                final_url = response.geturl()
                return {
                    "automated_status": response_status(url, final_url),
                    "http_status": response.status,
                    "final_url": final_url,
                    "redirected": final_url.rstrip("/") != url.rstrip("/"),
                    "error_type": "",
                    "error": "",
                }
        except HTTPError as exc:
            if exc.code == 405:
                try:
                    request = Request(url, method="GET", headers={"User-Agent": USER_AGENT, "Range": "bytes=0-0"})
                    with urlopen(request, timeout=timeout) as response:
                        final_url = response.geturl()
                        return {
                            "automated_status": response_status(url, final_url),
                            "http_status": response.status,
                            "final_url": final_url,
                            "redirected": final_url.rstrip("/") != url.rstrip("/"),
                            "error_type": "",
                            "error": "",
                        }
                except HTTPError as get_exc:
                    return {
                        "automated_status": status_from_http_error(get_exc.code),
                        "http_status": get_exc.code,
                        "final_url": url,
                        "redirected": False,
                        "error_type": type(get_exc).__name__,
                        "error": str(get_exc)[:300],
                    }
                except Exception as get_exc:  # noqa: BLE001 - record minimal error metadata
                    last_error = str(get_exc)
            else:
                return {
                    "automated_status": status_from_http_error(exc.code),
                    "http_status": exc.code,
                    "final_url": url,
                    "redirected": False,
                    "error_type": type(exc).__name__,
                    "error": str(exc)[:300],
                }
        except URLError as exc:
            last_error = str(exc.reason)
            if "getaddrinfo failed" in last_error or "NameResolutionError" in last_error:
                return {
                    "automated_status": "network_unavailable",
                    "http_status": "",
                    "final_url": url,
                    "redirected": False,
                    "error_type": type(exc).__name__,
                    "error": last_error[:300],
                }
        except TimeoutError as exc:
            last_error = str(exc)
        except Exception as exc:  # noqa: BLE001 - record minimal error metadata
            last_error = str(exc)
        if attempt < retries:
            time.sleep(backoff * (attempt + 1))
    return {
        "automated_status": "network_unavailable" if last_error else "error",
        "http_status": "",
        "final_url": url,
        "redirected": False,
        "error_type": "URLError",
        "error": last_error[:300],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-file", type=Path, default=DEFAULT_REVIEW_FILE)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS_DIR)
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--backoff", type=float, default=1.0)
    parser.add_argument("--sleep", type=float, default=0.25, help="Delay between URL checks.")
    args = parser.parse_args()

    args.results_dir.mkdir(parents=True, exist_ok=True)
    checked_at = datetime.now(timezone.utc).isoformat()
    output_rows = []
    for row_id, side, url in read_urls(args.review_file):
        result = check_url(url, args.timeout, args.retries, args.backoff)
        output_rows.append(
            {
                "id": row_id,
                "side": side,
                "source_url": url,
                "checked_at_utc": checked_at,
                **result,
            }
        )
        time.sleep(args.sleep)

    csv_path = args.results_dir / "source_link_check.csv"
    fieldnames = [
        "id",
        "side",
        "source_url",
        "checked_at_utc",
        "automated_status",
        "http_status",
        "final_url",
        "redirected",
        "error_type",
        "error",
    ]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    status_counts = Counter(row["automated_status"] for row in output_rows)
    summary = {
        "checked_at_utc": checked_at,
        "review_file": str(args.review_file),
        "url_count": len(output_rows),
        "automated_status_counts": dict(status_counts),
        "note": (
            "Reachability is mechanical metadata only and does not verify legal-text correctness. "
            "HTTP 401/403 are recorded as access_blocked, not as proof that a legal source is invalid."
        ),
    }
    summary_path = args.results_dir / "source_link_check_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
