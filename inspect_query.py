#!/usr/bin/env python3
"""
Inspect a Dune query to understand its structure and metadata.
This helps you understand what data you'll get before extracting everything.
"""

import requests
import json
import sys
from datetime import datetime


def inspect_query(api_key: str, query_id: int):
    """
    Fetch and display information about a Dune query.

    Args:
        api_key: Your Dune API key
        query_id: The query ID to inspect
    """
    base_url = "https://api.dune.com/api/v1"
    headers = {"x-dune-api-key": api_key}

    print(f"\n{'='*70}")
    print(f"INSPECTING QUERY: {query_id}")
    print(f"{'='*70}\n")

    # Fetch query results (limited to 10 rows for inspection)
    url = f"{base_url}/query/{query_id}/results"
    params = {"limit": 10}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()

        # Extract information
        result = data.get('result', {})
        rows = result.get('rows', [])
        metadata = result.get('metadata', {})

        # Display metadata
        print("QUERY METADATA:")
        print("-" * 70)
        if metadata:
            for key, value in metadata.items():
                print(f"  {key}: {value}")
        else:
            print("  No metadata available")

        # Display column information
        if rows:
            print(f"\nCOLUMNS ({len(rows[0])} total):")
            print("-" * 70)

            first_row = rows[0]
            for i, (col_name, col_value) in enumerate(first_row.items(), 1):
                value_type = type(col_value).__name__
                sample = str(col_value)[:50]
                if len(str(col_value)) > 50:
                    sample += "..."
                print(f"  {i:2}. {col_name:30} | Type: {value_type:10} | Sample: {sample}")

            print(f"\nSAMPLE DATA (first 3 rows):")
            print("-" * 70)
            for i, row in enumerate(rows[:3], 1):
                print(f"\nRow {i}:")
                for key, value in row.items():
                    print(f"  {key}: {value}")

            # Estimate full dataset size
            print(f"\n{'='*70}")
            print(f"SUMMARY:")
            print("-" * 70)
            print(f"  Columns: {len(first_row)}")
            print(f"  Sample rows fetched: {len(rows)}")
            print(f"  Estimated full dataset: Use limit parameter to get more")
            print(f"  Suggested table name: query_{query_id}")

        else:
            print("\n✗ No rows returned from this query")

        print(f"\n{'='*70}\n")

        return data

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            print("\n✗ Authentication failed! Check your API key.")
        elif e.response.status_code == 404:
            print(f"\n✗ Query {query_id} not found!")
        else:
            print(f"\n✗ HTTP Error: {e}")
        return None

    except Exception as e:
        print(f"\n✗ Error: {e}")
        return None


def suggest_table_name(query_id: int, columns: list) -> str:
    """Suggest a meaningful table name based on columns."""
    # Simple heuristic - you can customize this
    if not columns:
        return f"query_{query_id}"

    # Look for key terms in column names
    col_names = ' '.join(columns).lower()

    if 'wallet' in col_names and 'track' in col_names:
        return "wallet_tracking"
    elif 'dex' in col_names and 'volume' in col_names:
        return "dex_volume"
    elif 'lending' in col_names:
        return "lending_activity"
    elif 'token' in col_names:
        return "token_data"
    else:
        return f"query_{query_id}"


def main():
    print("""
╔════════════════════════════════════════════════════════════╗
║           Dune Query Inspector                             ║
╚════════════════════════════════════════════════════════════╝
    """)

    # Get API key
    api_key = input("Enter your Dune API key: ").strip()

    if not api_key:
        print("✗ API key required!")
        sys.exit(1)

    # Get query ID
    query_input = input("Enter query ID (or 'test' to use 6523963): ").strip()

    if query_input.lower() == 'test':
        query_id = 6523963
    else:
        try:
            query_id = int(query_input)
        except ValueError:
            print("✗ Invalid query ID!")
            sys.exit(1)

    # Inspect the query
    result = inspect_query(api_key, query_id)

    if result:
        # Ask if they want to inspect another
        while True:
            another = input("\nInspect another query? (y/n): ").strip().lower()
            if another == 'y':
                query_input = input("Enter query ID: ").strip()
                try:
                    query_id = int(query_input)
                    inspect_query(api_key, query_id)
                except ValueError:
                    print("✗ Invalid query ID!")
            else:
                break

        print("\n✓ Done! Use dune_extractor.py to extract all data.")


if __name__ == "__main__":
    main()
