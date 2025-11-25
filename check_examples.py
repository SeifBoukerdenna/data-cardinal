import sqlite3

DB_FILE = 'agency_leads.db'

def check_examples():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("--- SAMPLING 1 LEAD PER CATEGORY ---\n")

    # 1. Get list of all categories we created
    categories = cursor.execute("""
        SELECT DISTINCT main_category, sub_category
        FROM leads
        WHERE main_category != 'Uncategorized'
        ORDER BY main_category, sub_category
    """).fetchall()

    if not categories:
        print("No categories found! Did you run Script 4?")
        return

    # 2. Loop through and print one example for each
    for main, sub in categories:
        # Get the first company that matches this category
        row = cursor.execute("""
            SELECT company_name, city, naics_description, francais_description
            FROM leads
            WHERE main_category = ? AND sub_category = ?
            LIMIT 1
        """, (main, sub)).fetchone()

        if row:
            print(f"📂 [{main}] -> {sub}")
            print(f"   🏢 Company:  {row[0]}")
            print(f"   📍 City:     {row[1]}")
            print(f"   📋 NAICS:    {row[2]} / {row[3]}")
            print("-" * 50)

    conn.close()

if __name__ == "__main__":
    check_examples()