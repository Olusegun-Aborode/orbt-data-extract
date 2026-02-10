#!/usr/bin/env python3
"""
Helper script to extract query IDs from a Dune dashboard.
This script helps you identify all the query IDs used in a dashboard.
"""

import re
import json
import sys


def extract_from_html_file(html_file_path: str):
    """
    Extract query IDs from a saved HTML file of the dashboard.

    Instructions:
    1. Open the Dune dashboard in your browser
    2. Right-click -> "Save Page As" -> Save as "Complete Webpage"
    3. Run this script with the HTML file path
    """
    with open(html_file_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    # Look for query IDs in the HTML
    # Dune typically embeds query metadata in the page
    query_id_pattern = r'"query_id["\']?\s*:\s*(\d+)'
    query_ids = re.findall(query_id_pattern, html_content)

    # Also look for /query/{id} patterns in URLs
    url_pattern = r'/query/(\d+)'
    url_query_ids = re.findall(url_pattern, html_content)

    # Combine and deduplicate
    all_ids = set(query_ids + url_query_ids)

    return sorted([int(qid) for qid in all_ids])


def extract_from_browser_network(json_file_path: str):
    """
    Extract query IDs from browser network activity (HAR file or copied JSON).

    Instructions:
    1. Open the Dune dashboard in your browser
    2. Open Developer Tools (F12)
    3. Go to Network tab
    4. Refresh the page
    5. Right-click in network tab -> "Save all as HAR"
    6. Or find API calls and copy the JSON response
    """
    with open(json_file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract all numbers that look like query IDs (6-7 digits typically)
    query_ids = re.findall(r'"query_id["\']?\s*:\s*(\d{6,8})', content)

    return sorted(set([int(qid) for qid in query_ids]))


def manual_entry():
    """Guide user through manual entry of query IDs."""
    print("\n" + "="*60)
    print("MANUAL QUERY ID EXTRACTION")
    print("="*60)
    print("\nFollow these steps to find query IDs:")
    print("\n1. Open the dashboard: https://dune.com/orbt_official/orbt")
    print("2. For each chart/table on the dashboard:")
    print("   - Click the three dots (⋮) menu on the chart")
    print("   - Select 'View query' or 'Edit query'")
    print("   - The URL will show: dune.com/queries/{QUERY_ID}")
    print("   - Copy that query ID")
    print("\n3. Enter all query IDs below (one per line)")
    print("   Press Enter twice when done:\n")

    query_ids = []
    while True:
        line = input().strip()
        if not line:
            break
        try:
            qid = int(line)
            query_ids.append(qid)
            print(f"  ✓ Added query {qid}")
        except ValueError:
            print(f"  ✗ Invalid number: {line}")

    return sorted(query_ids)


def generate_config(query_ids: list):
    """Generate a config file for the extractor."""
    queries = []

    print("\n" + "="*60)
    print("QUERY CONFIGURATION")
    print("="*60)
    print("\nFor each query, you can optionally provide a name and table name.")
    print("Press Enter to skip and use defaults.\n")

    for qid in query_ids:
        print(f"\nQuery ID: {qid}")
        name = input(f"  Name (default: Query {qid}): ").strip()
        table_name = input(f"  Table name (default: query_{qid}): ").strip()

        query_config = {"id": qid}

        if name:
            query_config["name"] = name
        else:
            query_config["name"] = f"Query {qid}"

        if table_name:
            query_config["table_name"] = table_name
        else:
            query_config["table_name"] = f"query_{qid}"

        queries.append(query_config)

    # Save to JSON file
    config = {
        "dashboard": "orbt_official/orbt",
        "queries": queries
    }

    with open('dashboard_queries.json', 'w') as f:
        json.dump(config, f, indent=2)

    print("\n" + "="*60)
    print(f"✓ Configuration saved to: dashboard_queries.json")
    print(f"  Total queries: {len(queries)}")
    print("="*60)

    return config


def print_python_config(queries: list):
    """Print Python list format for direct use in the extractor."""
    print("\n" + "="*60)
    print("PYTHON CONFIGURATION")
    print("="*60)
    print("\nCopy this into dune_extractor.py QUERIES variable:\n")

    print("QUERIES = [")
    for q in queries:
        print(f'    {{"id": {q["id"]}, "name": "{q["name"]}", "table_name": "{q["table_name"]}"}},')
    print("]")
    print("\n" + "="*60)


def main():
    print("""
╔════════════════════════════════════════════════════════════╗
║        Dune Dashboard Query ID Finder                      ║
╚════════════════════════════════════════════════════════════╝
    """)

    print("Choose a method to extract query IDs:\n")
    print("1. Manual entry (recommended - most reliable)")
    print("2. From saved HTML file")
    print("3. From browser network JSON/HAR file")
    print()

    choice = input("Select option (1-3): ").strip()

    query_ids = []

    if choice == "1":
        query_ids = manual_entry()
    elif choice == "2":
        html_file = input("Enter path to HTML file: ").strip()
        query_ids = extract_from_html_file(html_file)
    elif choice == "3":
        json_file = input("Enter path to JSON/HAR file: ").strip()
        query_ids = extract_from_browser_network(json_file)
    else:
        print("Invalid choice!")
        sys.exit(1)

    if not query_ids:
        print("\n✗ No query IDs found!")
        sys.exit(1)

    print(f"\n✓ Found {len(query_ids)} unique query IDs:")
    for qid in query_ids:
        print(f"  - {qid}")

    # Generate configuration
    config = generate_config(query_ids)

    # Print Python format
    print_python_config(config['queries'])

    print("\n✓ Ready to use! Run dune_extractor.py to extract data.")


if __name__ == "__main__":
    main()
