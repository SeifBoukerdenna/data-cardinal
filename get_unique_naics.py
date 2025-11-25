import sqlite3
import pandas as pd

DB_FILE = 'agency_leads.db'

def get_unique_naics():
    conn = sqlite3.connect(DB_FILE)

    print("Fetching unique NAICS codes and descriptions...")

    # Query for distinct pairs
    query = """
    SELECT DISTINCT naics_code, naics_description
    FROM leads
    ORDER BY naics_code ASC
    """

    # Read into DataFrame
    df = pd.read_sql(query, conn)
    conn.close()

    # Export to CSV
    output_file = 'unique_naics_list.csv'
    df.to_csv(output_file, index=False)

    print(f"Done! Found {len(df)} unique categories.")
    print(f"Saved list to: {output_file}")

if __name__ == "__main__":
    get_unique_naics()