#!/usr/bin/env python3
"""
Dune Analytics Dashboard Data Extractor
Extracts all queries from a Dune dashboard and stores them in a local SQLite database.
"""

import requests
import sqlite3
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DuneExtractor:
    """Extract data from Dune Analytics and store in SQLite."""

    def __init__(self, api_key: str, db_path: str = "dune_data.db"):
        """
        Initialize the extractor.

        Args:
            api_key: Your Dune API key
            db_path: Path to SQLite database file
        """
        self.api_key = api_key
        self.db_path = db_path
        self.base_url = "https://api.dune.com/api/v1"
        self.headers = {"x-dune-api-key": api_key}
        self.conn = None

    def connect_db(self):
        """Connect to SQLite database."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        logger.info(f"Connected to database: {self.db_path}")

    def close_db(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")

    def init_metadata_table(self):
        """Create metadata table to track queries."""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS query_metadata (
                query_id INTEGER PRIMARY KEY,
                query_name TEXT,
                table_name TEXT,
                last_updated TIMESTAMP,
                row_count INTEGER,
                description TEXT
            )
        """)
        self.conn.commit()
        logger.info("Metadata table initialized")

    def fetch_query_results(self, query_id: int, limit: int = 500000) -> Dict[str, Any]:
        """
        Fetch results from a Dune query with pagination support.

        Args:
            query_id: The Dune query ID
            limit: Maximum number of rows to fetch total

        Returns:
            Dictionary containing query results and metadata
        """
        all_rows = []
        offset = 0
        batch_size = 25000  # Fetch in batches to avoid API limits
        
        logger.info(f"Fetching query {query_id}...")

        while offset < limit:
            url = f"{self.base_url}/query/{query_id}/results"
            params = {
                "limit": min(batch_size, limit - offset),
                "offset": offset
            }

            try:
                response = requests.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()

                rows = data.get('result', {}).get('rows', [])
                
                if not rows:
                    # No more data available
                    break
                
                all_rows.extend(rows)
                logger.info(f"Fetched batch: {len(rows)} rows (total so far: {len(all_rows)})")
                
                # If we got fewer rows than requested, we've reached the end
                if len(rows) < batch_size:
                    break
                    
                offset += len(rows)
                
                # Small delay between batches
                time.sleep(0.5)

            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching query {query_id} at offset {offset}: {e}")
                # If we have some data, return it; otherwise return None
                if all_rows:
                    break
                return None

        logger.info(f"Successfully fetched {len(all_rows)} total rows from query {query_id}")
        
        # Return in the same format as before
        return {
            'result': {
                'rows': all_rows,
                'metadata': {}
            }
        }

    def create_table_from_results(self, table_name: str, rows: List[Dict]) -> bool:
        """
        Create a table in SQLite based on the query results.

        Args:
            table_name: Name for the table
            rows: List of result rows

        Returns:
            True if successful, False otherwise
        """
        if not rows:
            logger.warning(f"No rows to create table {table_name}")
            return False

        # Get column names and infer types from first row
        first_row = rows[0]
        columns = []

        for key, value in first_row.items():
            # Sanitize column name
            col_name = key.replace(' ', '_').replace('-', '_').lower()

            # Infer SQLite type
            if isinstance(value, bool):
                col_type = "BOOLEAN"
            elif isinstance(value, int):
                col_type = "INTEGER"
            elif isinstance(value, float):
                col_type = "REAL"
            else:
                col_type = "TEXT"

            columns.append(f"{col_name} {col_type}")

        # Add metadata columns
        columns.append("extracted_at TIMESTAMP")

        # Create table
        cursor = self.conn.cursor()

        # Drop existing table if it exists
        cursor.execute(f"DROP TABLE IF EXISTS {table_name}")

        # Create new table
        create_sql = f"CREATE TABLE {table_name} ({', '.join(columns)})"
        cursor.execute(create_sql)

        self.conn.commit()
        logger.info(f"Created table: {table_name}")
        return True

    def insert_results(self, table_name: str, rows: List[Dict]) -> int:
        """
        Insert query results into the database.

        Args:
            table_name: Name of the table
            rows: List of result rows

        Returns:
            Number of rows inserted
        """
        if not rows:
            return 0

        cursor = self.conn.cursor()
        extracted_at = datetime.now().isoformat()

        # Get column names (sanitized)
        first_row = rows[0]
        col_names = [key.replace(' ', '_').replace('-', '_').lower() for key in first_row.keys()]
        col_names.append('extracted_at')

        # Prepare insert statement
        placeholders = ', '.join(['?' for _ in col_names])
        insert_sql = f"INSERT INTO {table_name} ({', '.join(col_names)}) VALUES ({placeholders})"

        # Insert all rows
        inserted = 0
        for row in rows:
            values = []
            for key in first_row.keys():
                value = row.get(key)
                # Convert lists and dicts to JSON strings
                if isinstance(value, (list, dict)):
                    value = json.dumps(value)
                values.append(value)
            values.append(extracted_at)
            cursor.execute(insert_sql, values)
            inserted += 1

        self.conn.commit()
        logger.info(f"Inserted {inserted} rows into {table_name}")
        return inserted

    def update_metadata(self, query_id: int, query_name: str, table_name: str, row_count: int, description: str = ""):
        """Update the metadata table with query information."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO query_metadata
            (query_id, query_name, table_name, last_updated, row_count, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (query_id, query_name, table_name, datetime.now().isoformat(), row_count, description))
        self.conn.commit()

    def process_query(self, query_id: int, query_name: str = None, table_name: str = None):
        """
        Process a single query: fetch data and store in database.

        Args:
            query_id: The Dune query ID
            query_name: Optional name for the query
            table_name: Optional custom table name (defaults to query_{query_id})
        """
        if not query_name:
            query_name = f"Query {query_id}"

        if not table_name:
            table_name = f"query_{query_id}"

        # Fetch results
        result = self.fetch_query_results(query_id)

        if not result or 'result' not in result:
            logger.error(f"Failed to fetch query {query_id}")
            return False

        rows = result['result'].get('rows', [])
        metadata = result['result'].get('metadata', {})

        if not rows:
            logger.warning(f"No rows returned for query {query_id}")
            return False

        # Create table and insert data
        if self.create_table_from_results(table_name, rows):
            row_count = self.insert_results(table_name, rows)

            # Update metadata
            description = f"Columns: {len(rows[0])} | Rows: {row_count}"
            self.update_metadata(query_id, query_name, table_name, row_count, description)

            logger.info(f"✓ Successfully processed query {query_id} -> {table_name}")
            return True

        return False

    def extract_all(self, queries: List[Dict[str, Any]]):
        """
        Extract all queries from the dashboard.

        Args:
            queries: List of dictionaries with 'id', 'name', and optional 'table_name'
        """
        self.connect_db()
        self.init_metadata_table()

        total = len(queries)
        successful = 0

        logger.info(f"Starting extraction of {total} queries...")

        for i, query_info in enumerate(queries, 1):
            query_id = query_info['id']
            query_name = query_info.get('name', f"Query {query_id}")
            table_name = query_info.get('table_name', f"query_{query_id}")

            logger.info(f"\n[{i}/{total}] Processing: {query_name} (ID: {query_id})")

            if self.process_query(query_id, query_name, table_name):
                successful += 1

            # Rate limiting - be nice to Dune API
            if i < total:
                time.sleep(1)

        self.close_db()

        logger.info(f"\n{'='*60}")
        logger.info(f"Extraction complete!")
        logger.info(f"Successfully processed: {successful}/{total} queries")
        logger.info(f"Database saved to: {self.db_path}")
        logger.info(f"{'='*60}")


def main():
    """Main function to run the extractor."""

    # Configuration
    API_KEY = "g1ftPiZnBEJH8nlFNsubR0yd1gK9Ub5h"  # Your Dune API key
    DB_PATH = "orbt_dashboard.db"

    # List of queries from the ORBT dashboard
    # Extracted from: https://dune.com/orbt_official/orbt
    QUERIES = [
        {"id": 6607883, "name": "Query 6607883", "table_name": "query_6607883"},
        {"id": 6523944, "name": "Query 6523944", "table_name": "query_6523944"},
        {"id": 6523953, "name": "Query 6523953", "table_name": "query_6523953"},
        {"id": 6523954, "name": "Query 6523954", "table_name": "query_6523954"},
        {"id": 6523955, "name": "Query 6523955", "table_name": "query_6523955"},
        {"id": 6523959, "name": "Query 6523959", "table_name": "query_6523959"},
        {"id": 6523967, "name": "Query 6523967", "table_name": "query_6523967"},
        {"id": 6523964, "name": "Query 6523964", "table_name": "query_6523964"},
        {"id": 6523963, "name": "Total Wallet Tracked", "table_name": "total_wallet_tracked"},
        {"id": 6523980, "name": "Query 6523980", "table_name": "query_6523980"},
    ]

    # Initialize extractor
    extractor = DuneExtractor(api_key=API_KEY, db_path=DB_PATH)

    # Extract all data
    extractor.extract_all(QUERIES)


if __name__ == "__main__":
    main()
