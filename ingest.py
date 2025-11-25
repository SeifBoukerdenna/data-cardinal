import pandas as pd
import sqlite3
import os

# ================= CONFIGURATION =================
SOURCE_FILE = '/Users/malikmacbook/Downloads/quebecEXCEL.xlsx'  # Your downloaded file name
DB_FILE = 'agency_leads.db'     # The database file to create
# =================================================

def ingest_data():
    if not os.path.exists(SOURCE_FILE):
        print(f"ERROR: Could not find {SOURCE_FILE}")
        return

    print(f"--- STEP 1: Reading {SOURCE_FILE} ---")
    print("Loading data into memory (this may take 30-60 seconds)...")

    # Load all columns, force everything to string to avoid errors
    df = pd.read_excel(SOURCE_FILE, engine='openpyxl', dtype=str)

    # Clean Column Headers: "Naics Description" -> "naics_description"
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')

    print(f"--- STEP 2: Saving to SQLite ({DB_FILE}) ---")
    conn = sqlite3.connect(DB_FILE)

    # Write to SQL
    df.to_sql('leads', conn, if_exists='replace', index=False, chunksize=10000)

    # Create an index on the description column to make future searches instant
    conn.execute("CREATE INDEX IF NOT EXISTS idx_desc ON leads (naics_description)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_city ON leads (city)")

    row_count = conn.execute("SELECT count(*) FROM leads").fetchone()[0]
    conn.close()

    print(f"SUCCESS: {row_count} companies saved to database.")

if __name__ == "__main__":
    ingest_data()