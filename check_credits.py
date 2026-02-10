#!/usr/bin/env python3
"""
Check Dune API extraction status and estimate credits needed.
"""

import sqlite3
import sys


def check_extraction_status(db_path="orbt_dashboard.db"):
    """Check which queries are incomplete and estimate credits needed."""

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print("\n" + "="*70)
        print("EXTRACTION STATUS CHECK")
        print("="*70)

        # Get all queries and their status
        cursor.execute("""
            SELECT query_id, query_name, table_name, row_count
            FROM query_metadata
            ORDER BY row_count DESC
        """)

        rows = cursor.fetchall()

        if not rows:
            print("\n✗ No extraction metadata found!")
            return

        print("\nCurrent Status:")
        print("-" * 70)
        print(f"{'Query ID':<12} {'Table Name':<30} {'Rows':<12}")
        print("-" * 70)

        total_rows = 0
        incomplete_queries = []

        for query_id, query_name, table_name, row_count in rows:
            print(f"{query_id:<12} {table_name:<30} {row_count:>10,}")
            total_rows += row_count or 0

            # Identify incomplete queries (those with exactly 10k or 75k rows are likely partial)
            if row_count in [10000, 75000]:
                incomplete_queries.append({
                    'id': query_id,
                    'name': query_name,
                    'table_name': table_name,
                    'current_rows': row_count
                })

        print("-" * 70)
        print(f"Total rows extracted: {total_rows:,}")
        print()

        if incomplete_queries:
            print("\n" + "="*70)
            print("INCOMPLETE QUERIES DETECTED")
            print("="*70)
            print("\nThese queries likely have more data available:")

            for q in incomplete_queries:
                print(f"\n  • {q['name']} (ID: {q['id']})")
                print(f"    Current rows: {q['current_rows']:,}")
                print(f"    Table: {q['table_name']}")

            print("\n" + "-"*70)
            print("CREDIT ESTIMATION")
            print("-"*70)

            # Estimate credits needed (very rough)
            # Assuming each query might have 100k-500k total rows
            # And they already got 10k-75k
            estimates = {
                10000: 100,   # If you have 10k, might need ~100k more (100 credits)
                75000: 50     # If you have 75k, might need ~50k more (50 credits)
            }

            total_estimated_credits = 0
            for q in incomplete_queries:
                estimated = estimates.get(q['current_rows'], 50)
                total_estimated_credits += estimated
                print(f"  {q['name']}: ~{estimated} credits (rough estimate)")

            print(f"\n  Total estimated: ~{total_estimated_credits} credits")
            print(f"  Your remaining credits: ~1,500")

            if total_estimated_credits < 1500:
                print(f"\n  ✓ You have enough credits! Safe to proceed.")
            else:
                print(f"\n  ⚠ Might be tight. Extraction will stop if credits run out.")
                print(f"    You can resume later when credits reset.")

            print("\n" + "="*70)
            print("RECOMMENDED ACTION")
            print("="*70)
            print("\nRun the smart extractor to complete these queries:")
            print("  python3 'Dune extractor smart'")
            print("\nSettings:")
            print("  • Small batch sizes (5,000 rows/request)")
            print("  • 3s delay between batches")
            print("  • Saves progress after each batch")
            print("  • Can resume if interrupted/credit limit hit")

        else:
            print("\n✓ All queries appear complete!")
            print("  No incomplete extractions detected.")

        print("\n" + "="*70 + "\n")

        conn.close()

    except sqlite3.Error as e:
        print(f"\n✗ Database error: {e}")
        print(f"  Make sure {db_path} exists and contains extraction data.")
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    db_path = sys.argv[1] if len(sys.argv) > 1 else "orbt_dashboard.db"
    check_extraction_status(db_path)
