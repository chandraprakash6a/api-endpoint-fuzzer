#!/usr/bin/env python3

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional, Tuple
import requests

DEFAULT_PATHS = [
    ".env",
    ".git/config",
    "robots.txt",
    "sitemap.xml",
    "swagger.json",
    "openapi.json",
    "api-docs",
    "v1/users",
    "v1/orders",
    "v1/health",
    "api/v1/status",
    "api/config",
    "admin",
    "admin/login",
    "dashboard",
    "debug",
    "metrics",
    "actuator/health",
    "actuator/env",
    "graphql",
    "backup.zip",
    "config.json"
]


def load_wordlist(filepath: Optional[str]) -> List[str]:
    if not filepath:
        return DEFAULT_PATHS
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return [line.strip().lstrip("/") for line in f if line.strip() and not line.startswith("#")]


def probe_path(base_url: str, path: str, timeout: int, allowed_codes: List[int]) -> Optional[Tuple[int, int, str]]:
    target = f"{base_url.rstrip('/')}/{path.lstrip('/')}"
    try:
        resp = requests.get(target, timeout=timeout, allow_redirects=False)
        if resp.status_code in allowed_codes:
            return (resp.status_code, len(resp.content), target)
    except requests.RequestException:
        pass
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-threaded REST API endpoint and sensitive file fuzzer.")
    parser.add_argument("--url", required=True, help="Base target URL (e.g., http://127.0.0.1:8080)")
    parser.add_argument("--wordlist", help="Path to custom wordlist file (uses built-in API/config list if omitted)")
    parser.add_argument("--threads", type=int, default=10, help="Number of concurrent worker threads (default: 10)")
    parser.add_argument("--timeout", type=int, default=5, help="Request timeout in seconds (default: 5)")
    parser.add_argument(
        "--codes",
        default="200,201,204,301,302,401,403",
        help="Comma-separated HTTP status codes to report (default: 200,201,204,301,302,401,403)"
    )
    args = parser.parse_args()

    allowed_codes = [int(c.strip()) for c in args.codes.split(",") if c.strip().isdigit()]
    paths = load_wordlist(args.wordlist)

    print(f"Target:  {args.url}")
    print(f"Paths:   {len(paths)} | Threads: {args.threads}\n")

    hits = 0
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = {
            executor.submit(probe_path, args.url, path, args.timeout, allowed_codes): path
            for path in paths
        }
        for future in as_completed(futures):
            result = future.result()
            if result:
                status, size, full_url = result
                hits += 1
                print(f"[{status}] {full_url} ({size} bytes)")

    print(f"\nScan complete. {hits} matching endpoint(s) found.")


if __name__ == "__main__":
    main()
