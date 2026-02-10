# Dune Analytics Data Extractor

Extract all data from a Dune Analytics dashboard and store it in your own local SQLite database - no CSV exports needed!

## 🎯 What This Does

This tool pulls ALL the data from the ORBT Dune dashboard (https://dune.com/orbt_official/orbt) directly into a local SQLite database that you control. You can:

- Extract all queries from the dashboard automatically
- Store everything in a structured SQLite database
- Query your local data with SQL anytime
- Avoid manual CSV exports
- Update your data whenever you want

## 📋 What You Need

1. **Python 3.7+** installed on your computer
2. **Dune API Key** (you mentioned you have this!)
   - Get it from: https://dune.com/settings/api

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

(This just installs the `requests` library)

### Step 2: Find All Query IDs from the Dashboard

You need to identify all the query IDs used in the ORBT dashboard. Use the helper script:

```bash
python find_query_ids.py
```

This will guide you through extracting query IDs. The easiest method is **manual entry**:

1. Open https://dune.com/orbt_official/orbt in your browser
2. For each chart/table/metric on the dashboard:
   - Click the three dots (⋮) menu on the visualization
   - Click "View query" or "Edit query"
   - Note the URL: `dune.com/queries/XXXXXXX` ← that number is the query ID
3. Enter all the query IDs into the script
4. Give each query a descriptive name (or press Enter for defaults)

The script will create a `dashboard_queries.json` file with all your queries.

### Step 3: (Optional) Inspect Individual Queries

Before extracting everything, you can inspect what data you'll get:

```bash
python inspect_query.py
```

Enter your API key and a query ID (like `6523963`), and it will show you:
- Column names and data types
- Sample rows
- Metadata about the query

### Step 4: Configure the Extractor

Edit `dune_extractor.py` and update these two lines:

```python
API_KEY = "YOUR_DUNE_API_KEY_HERE"  # Paste your actual Dune API key
```

Then copy the QUERIES list from the output of `find_query_ids.py` script, or manually add them:

```python
QUERIES = [
    {"id": 6523963, "name": "Total Wallet Tracked", "table_name": "total_wallet_tracked"},
    {"id": 1234567, "name": "DEX Volume", "table_name": "dex_volume"},
    # ... add all your queries here
]
```

### Step 5: Extract All Data

Run the extractor:

```bash
python dune_extractor.py
```

This will:
1. Connect to Dune API
2. Fetch data from each query
3. Create a SQLite database (`orbt_dashboard.db`)
4. Store all data in organized tables
5. Track metadata about each extraction

**Progress will be shown in real-time:**
```
[1/15] Processing: Total Wallet Tracked (ID: 6523963)
Fetching query 6523963...
Successfully fetched 308638 rows from query 6523963
Created table: total_wallet_tracked
Inserted 308638 rows into total_wallet_tracked
✓ Successfully processed query 6523963 -> total_wallet_tracked
```

## 📊 Using Your Data

Once extraction is complete, you'll have a file called `orbt_dashboard.db`. This is a SQLite database containing all your data!

### Query Your Data with SQL

You can use any SQLite tool to query your data:

**Option 1: Command Line**
```bash
sqlite3 orbt_dashboard.db

# Then run SQL queries:
SELECT * FROM total_wallet_tracked LIMIT 10;
SELECT * FROM query_metadata;
```

**Option 2: Python**
```python
import sqlite3

conn = sqlite3.connect('orbt_dashboard.db')
cursor = conn.cursor()

# See all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print(cursor.fetchall())

# Query specific data
cursor.execute("SELECT * FROM total_wallet_tracked LIMIT 5")
for row in cursor.fetchall():
    print(row)

conn.close()
```

**Option 3: GUI Tools**
- [DB Browser for SQLite](https://sqlitebrowser.org/) (Free, visual interface)
- [DBeaver](https://dbeaver.io/) (Free, powerful)
- [TablePlus](https://tableplus.com/) (Paid, beautiful UI)

### Check What's in Your Database

The `query_metadata` table tracks all your extractions:

```sql
SELECT query_id, query_name, table_name, row_count, last_updated
FROM query_metadata;
```

## 📁 Files Created

After running the extractor:

```
your-folder/
├── dune_extractor.py          # Main extraction script
├── find_query_ids.py          # Helper to find query IDs
├── inspect_query.py           # Helper to inspect queries
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── dashboard_queries.json     # Your query configuration (created by find_query_ids.py)
└── orbt_dashboard.db          # YOUR LOCAL DATABASE! ✨
```

## 🔄 Updating Your Data

To refresh your data, just run the extractor again:

```bash
python dune_extractor.py
```

It will replace all tables with fresh data from Dune.

## 🎨 Database Structure

Each query becomes a table in your database:

```
orbt_dashboard.db
├── query_metadata          # Tracks all queries
├── total_wallet_tracked    # Data from query 6523963
├── dex_volume             # Data from another query
├── lending_activity       # Data from another query
└── ...                    # One table per query
```

Each data table includes:
- All columns from the Dune query
- `extracted_at` timestamp (when data was pulled)

The `query_metadata` table tracks:
- `query_id` - Dune query ID
- `query_name` - Human-readable name
- `table_name` - Where the data is stored
- `last_updated` - When it was last extracted
- `row_count` - How many rows
- `description` - Additional info

## 🔧 Customization

### Change Database Location

In `dune_extractor.py`:
```python
DB_PATH = "/path/to/your/database.db"
```

### Adjust Rate Limiting

By default, there's a 1-second delay between queries to be nice to Dune's API. Adjust in `extract_all()`:

```python
time.sleep(1)  # Change to 0.5 for faster, 2 for safer
```

### Fetch More Rows

Default limit is 10,000 rows per query. Increase it:

```python
def fetch_query_results(self, query_id: int, limit: int = 100000):  # Increase limit
```

## 🐛 Troubleshooting

**"Authentication failed"**
- Check your Dune API key is correct
- Make sure you pasted it into `dune_extractor.py`

**"Query not found"**
- Verify the query ID is correct
- Check if the query is public (private queries need special access)

**"No rows returned"**
- Query might be empty
- Check the query on Dune.com to verify it has data

**Rate limit errors**
- Increase the `time.sleep()` delay between queries
- Check your Dune API plan limits

## 📈 Example Queries

Once you have your data, here are some useful SQL queries:

```sql
-- See all available tables
SELECT name FROM sqlite_master WHERE type='table';

-- Check extraction status
SELECT query_name, row_count, last_updated
FROM query_metadata
ORDER BY last_updated DESC;

-- Find largest tables
SELECT table_name, row_count
FROM query_metadata
ORDER BY row_count DESC;

-- Combine data from multiple tables (example)
SELECT w.wallet_address, d.dex_volume
FROM total_wallet_tracked w
JOIN dex_volume d ON w.wallet_address = d.wallet_address
LIMIT 100;
```

## 🎯 Next Steps

Now that you have your data locally:

1. **Analyze in Python/R** - Import the SQLite database
2. **Build dashboards** - Use Tableau, Power BI, or Metabase
3. **Create reports** - Export specific datasets
4. **Run custom queries** - No limits, it's your data!
5. **Automate updates** - Schedule the extractor to run daily/weekly

## 💡 Tips

- **Start small**: Test with 1-2 queries first
- **Name tables well**: Use descriptive names like `wallet_activity` not `query_123`
- **Document queries**: Add descriptions in the configuration
- **Backup your database**: Copy `orbt_dashboard.db` regularly
- **Version control**: Track changes to your extraction scripts

## 🆘 Need Help?

Common issues:

1. **Finding all query IDs**: Systematically go through each visualization on the dashboard
2. **Large datasets**: Increase the limit parameter or paginate through results
3. **API limits**: Check your Dune plan at https://dune.com/settings/api

## ✨ You're All Set!

You now have complete control over your Dune dashboard data. No more manual exports, no more waiting - just query your local database whenever you need it!
