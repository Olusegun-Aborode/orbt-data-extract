#!/usr/bin/env python3
"""
Quick Start Test Script
Test the Dune extraction with a single query before extracting the entire dashboard.
"""

import requests
import sqlite3
from datetime import datetime
import sys


def test_extraction(api_key: str):
    """
    Test extraction with query 6523963 (Total Wallet Tracked).

    Args:
        api_key: Your Dune API key
    """
    query_id = 6523963
    db_path = "orbt_test.db"

    print("\n" + "="*70)
    print("QUICK START TEST - Extracting Single Query")
    print("="*70)
    print(f"\nQuery ID: {query_id}")
    print(f"Database: {db_path}")
    print("\nThis will test the extraction process with one query.")
    print("If this works, you're ready to extract the full dashboard!\n")

    # Step 1: Fetch data from Dune
    print("Step 1: Fetching data from Dune API...")
    print("-" * 70)

    url = f"https://api.dune.com/api/v1/query/{query_id}/results"
    headers = {"x-dune-api-key": api_key}
    params = {"limit": 1000}  # Test with 1000 rows

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()

        result = data.get('result', {})
        rows = result.get('rows', [])

        if not rows:
            print("✗ No data returned from query!")
            print("  Check if the query is public and has data.")
            return False

        print(f"✓ Successfully fetched {len(rows)} rows")
        print(f"  Columns: {len(rows[0])}")
        print(f"  Column names: {', '.join(list(rows[0].keys())[:5])}...")

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            print("\n✗ AUTHENTICATION FAILED!")
            print("  Your API key is invalid or expired.")
            print("  Get a new one from: https://dune.com/settings/api")
        elif e.response.status_code == 404:
            print(f"\n✗ Query {query_id} not found!")
        else:
            print(f"\n✗ HTTP Error {e.response.status_code}: {e}")
        return False

    except Exception as e:
        print(f"\n✗ Error fetching data: {e}")
        return False

    # Step 2: Create SQLite database
    print("\nStep 2: Creating SQLite database...")
    print("-" * 70)

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Create table
        first_row = rows[0]
        columns = []

        for key, value in first_row.items():
            col_name = key.replace(' ', '_').replace('-', '_').lower()
            if isinstance(value, bool):
                col_type = "BOOLEAN"
            elif isinstance(value, int):
                col_type = "INTEGER"
            elif isinstance(value, float):
                col_type = "REAL"
            else:
                col_type = "TEXT"
            columns.append(f"{col_name} {col_type}")

        columns.append("extracted_at TIMESTAMP")

        table_name = "total_wallet_tracked"
        cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
        create_sql = f"CREATE TABLE {table_name} ({', '.join(columns)})"
        cursor.execute(create_sql)

        print(f"✓ Created table: {table_name}")

    except Exception as e:
        print(f"\n✗ Error creating database: {e}")
        conn.close()
        return False

    # Step 3: Insert data
    print("\nStep 3: Inserting data into database...")
    print("-" * 70)

    try:
        col_names = [key.replace(' ', '_').replace('-', '_').lower() for key in first_row.keys()]
        col_names.append('extracted_at')

        placeholders = ', '.join(['?' for _ in col_names])
        insert_sql = f"INSERT INTO {table_name} ({', '.join(col_names)}) VALUES ({placeholders})"

        extracted_at = datetime.now().isoformat()
        inserted = 0

        for row in rows:
            values = [row.get(key) for key in first_row.keys()]
            values.append(extracted_at)
            cursor.execute(insert_sql, values)
            inserted += 1

        conn.commit()
        print(f"✓ Inserted {inserted} rows")

    except Exception as e:
        print(f"\n✗ Error inserting data: {e}")
        conn.close()
        return False

    # Step 4: Verify data
    print("\nStep 4: Verifying data...")
    print("-" * 70)

    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"✓ Database contains {count} rows")

        cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
        sample_rows = cursor.fetchall()

        print("\nSample data (first 3 rows):")
        for i, row in enumerate(sample_rows, 1):
            print(f"  Row {i}: {row[:3]}...")  # Show first 3 columns

        conn.close()

    except Exception as e:
        print(f"\n✗ Error verifying data: {e}")
        return False

    # Success!
    print("\n" + "="*70)
    print("✓ SUCCESS! TEST EXTRACTION COMPLETE")
    print("="*70)
    print(f"\nYour test database is ready: {db_path}")
    print("\nTry querying it:")
    print(f"  sqlite3 {db_path}")
    print(f"  SELECT * FROM {table_name} LIMIT 10;")
    print("\nNext steps:")
    print("  1. Run 'python find_query_ids.py' to identify all dashboard queries")
    print("  2. Configure 'dune_extractor.py' with your API key and query list")
    print("  3. Run 'python dune_extractor.py' to extract everything!")
    print("\n" + "="*70 + "\n")

    return True


def main():
    print("""
╔════════════════════════════════════════════════════════════╗
║           Quick Start Test                                 ║
║           Test Dune extraction with one query              ║
╚════════════════════════════════════════════════════════════╝
    """)

    api_key = input("Enter your Dune API key: ").strip()

    if not api_key:
        print("\n✗ API key required!")
        print("Get your API key from: https://dune.com/settings/api")
        sys.exit(1)

    success = test_extraction(api_key)

    if not success:
        print("\n✗ Test failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
