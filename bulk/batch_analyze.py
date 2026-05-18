#!/usr/bin/env python3
"""
Bulk analysis CLI — reads URLs from a CSV and exports results.

Usage:
    python bulk/batch_analyze.py input.csv
    python bulk/batch_analyze.py input.csv --output results.csv --concurrency 5
    python bulk/batch_analyze.py input.csv --format json
    python bulk/batch_analyze.py input.csv --url-column listing_url
"""

import asyncio
import argparse
import csv
import json
import sys
import os
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))
from analyzer import analyze_url


def load_urls(path: str, url_column: str) -> list[str]:
    urls = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if url_column not in (reader.fieldnames or []):
            candidates = [c for c in (reader.fieldnames or []) if "url" in c.lower()]
            if not candidates:
                print(f"Error: column '{url_column}' not found. Available columns: {reader.fieldnames}")
                sys.exit(1)
            url_column = candidates[0]
            print(f"Using column: '{url_column}'")
        for row in reader:
            url = row[url_column].strip()
            if url:
                urls.append(url)
    return urls


async def run(urls: list[str], concurrency: int) -> list[dict]:
    semaphore = asyncio.Semaphore(concurrency)
    total = len(urls)

    async def bounded(i, url):
        async with semaphore:
            print(f"  [{i}/{total}] Analyzing: {url[:80]}")
            result = await analyze_url(url)
            return {"url": url, **result}

    tasks = [bounded(i + 1, url) for i, url in enumerate(urls)]
    return await asyncio.gather(*tasks)


def export_csv(results: list[dict], output_path: str):
    fieldnames = [
        "url", "product_name", "category", "seller", "price",
        "overall_score",
        "title_score", "description_score", "photos_score",
        "price_score", "keywords_score", "category_score",
        "pros", "cons", "recommendations", "error"
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in results:
            dims = r.get("dimensions", {})
            writer.writerow({
                "url": r.get("url", ""),
                "product_name": r.get("product_name", ""),
                "category": r.get("category", ""),
                "seller": r.get("seller", ""),
                "price": r.get("price", ""),
                "overall_score": r.get("overall_score", ""),
                "title_score": dims.get("title", {}).get("score", ""),
                "description_score": dims.get("description", {}).get("score", ""),
                "photos_score": dims.get("photos", {}).get("score", ""),
                "price_score": dims.get("price", {}).get("score", ""),
                "keywords_score": dims.get("keywords", {}).get("score", ""),
                "category_score": dims.get("category", {}).get("score", ""),
                "pros": " | ".join(r.get("pros", [])),
                "cons": " | ".join(r.get("cons", [])),
                "recommendations": " | ".join(r.get("recommendations", [])),
                "error": r.get("error", ""),
            })


def export_json(results: list[dict], output_path: str):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def print_summary(results: list[dict]):
    ok = [r for r in results if "overall_score" in r]
    errors = [r for r in results if "error" in r]
    if ok:
        avg = sum(r["overall_score"] for r in ok) / len(ok)
        best = max(ok, key=lambda r: r["overall_score"])
        worst = min(ok, key=lambda r: r["overall_score"])
        print(f"\n--- Summary ---")
        print(f"  Total analyzed   : {len(results)}")
        print(f"  Successful       : {len(ok)}")
        print(f"  Errors           : {len(errors)}")
        print(f"  Average score    : {avg:.1f}/100")
        print(f"  Best listing     : {best['product_name']} ({best['overall_score']}/100)")
        print(f"  Worst listing    : {worst['product_name']} ({worst['overall_score']}/100)")


def main():
    parser = argparse.ArgumentParser(description="Bulk Mercado Libre listing analyzer")
    parser.add_argument("input", help="Input CSV file with URLs")
    parser.add_argument("--output", help="Output file (default: ml_analysis_<timestamp>.csv)")
    parser.add_argument("--format", choices=["csv", "json"], default="csv", help="Output format")
    parser.add_argument("--concurrency", type=int, default=3, help="Parallel analyses (default: 3)")
    parser.add_argument("--url-column", default="url", help="Name of the column containing URLs")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is not set")
        sys.exit(1)

    urls = load_urls(args.input, args.url_column)
    if not urls:
        print("No URLs found in the file.")
        sys.exit(1)

    print(f"Analyzing {len(urls)} listings (concurrency: {args.concurrency})...\n")
    results = asyncio.run(run(urls, args.concurrency))

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ext = args.format
    output = args.output or f"ml_analysis_{timestamp}.{ext}"

    if args.format == "csv":
        export_csv(results, output)
    else:
        export_json(results, output)

    print(f"\nResults saved to: {output}")
    print_summary(results)


if __name__ == "__main__":
    main()
