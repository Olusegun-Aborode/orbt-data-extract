#!/usr/bin/env python3
"""
Export all ORBT database tables to CSV files for Google Sheets import.
"""

import sqlite3
import csv
import os
from datetime import datetime


def export_tables_to_csv(db_path="orbt_dashboard.db", output_dir="csv_exports"):
    """Export each table to a separate CSV file."""
    
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"✓ Created directory: {output_dir}/")
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables except metadata
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name != 'query_metadata'
        ORDER BY name
    """)
    
    tables = [row[0] for row in cursor.fetchall()]
    
    if not tables:
        print("✗ No tables found in database!")
        return
    
    print(f"\n{'='*70}")
    print(f"EXPORTING {len(tables)} TABLES TO CSV")
    print(f"{'='*70}\n")
    
    total_rows = 0
    
    for table_name in tables:
        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = cursor.fetchone()[0]
        
        # Skip empty tables
        if row_count == 0:
            print(f"⊘ {table_name}: Skipped (empty)")
            continue
        
        # Export to CSV
        csv_filename = f"{output_dir}/{table_name}.csv"
        
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        # Get column names
        column_names = [description[0] for description in cursor.description]
        
        # Write CSV
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(column_names)  # Header
            writer.writerows(rows)  # Data
        
        file_size = os.path.getsize(csv_filename)
        size_mb = file_size / (1024 * 1024)
        
        print(f"✓ {table_name}")
        print(f"  → {csv_filename}")
        print(f"  → {row_count:,} rows, {size_mb:.2f} MB")
        print()
        
        total_rows += row_count
    
    conn.close()
    
    print(f"{'='*70}")
    print(f"EXPORT COMPLETE!")
    print(f"{'='*70}")
    print(f"Total tables exported: {len(tables)}")
    print(f"Total rows: {total_rows:,}")
    print(f"Output directory: {output_dir}/")
    print(f"\nTo import into Google Sheets:")
    print(f"1. Go to Google Sheets")
    print(f"2. File → Import → Upload")
    print(f"3. Select CSV files from {output_dir}/")
    print(f"4. Choose 'Create new spreadsheet' or 'Insert new sheet'")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    export_tables_to_csv()
