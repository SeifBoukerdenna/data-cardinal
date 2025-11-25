import sqlite3
import pandas as pd
import os

DB_FILE = 'agency_leads.db'

def run_categorization():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("--- STEP 1: Preparing Categories ---")
    # 1. Add a 'category' column if it doesn't exist yet
    try:
        cursor.execute("ALTER TABLE leads ADD COLUMN category TEXT")
    except sqlite3.OperationalError:
        pass # Column already exists

    # Reset all to Uncategorized first
    cursor.execute("UPDATE leads SET category = 'Uncategorized'")

    print("--- STEP 2: Applying Rules (SQL) ---")

    # =================================================================
    # RULE 1: RECYCLING (Based on NAICS 562 and keywords)
    # =================================================================
    print("Tagging Recycling...")
    cursor.execute("""
        UPDATE leads SET category = 'Recycling'
        WHERE (naics_code LIKE '562%')
           OR (naics_description LIKE '%recycl%')
           OR (francais_description LIKE '%recycl%')
    """)

    # =================================================================
    # RULE 2: MANUFACTURING
    # Logic: NAICS 31-33 OR 'Machine Shops' (which you had 4766 of!)
    # =================================================================
    print("Tagging Manufacturing...")
    cursor.execute("""
        UPDATE leads SET category = 'Manufacturing'
        WHERE category = 'Uncategorized'
        AND (
            (naics_code LIKE '31%' OR naics_code LIKE '32%' OR naics_code LIKE '33%')
            OR (naics_description LIKE '%machine shop%')
            OR (naics_description LIKE '%manufactur%')
        )
    """)

    # =================================================================
    # RULE 3: SMALL CONSTRUCTION
    # Logic: 'General Contractors', 'Excavating', 'Carpenters' (from your Top 20)
    # FILTER: Exclude the massive companies (Over 10,000 employees)
    # =================================================================
    print("Tagging Small Construction...")
    cursor.execute("""
        UPDATE leads SET category = 'Small Construction'
        WHERE category = 'Uncategorized'
        AND (
            naics_code LIKE '23%'
            OR naics_description LIKE '%general contractor%'
            OR naics_description LIKE '%excavating%'
            OR naics_description LIKE '%carpenter%'
            OR naics_description LIKE '%window%'
            OR naics_description LIKE '%door%'
        )
        AND employee_size NOT LIKE '%OVER 10,000%'
        AND employee_size NOT LIKE '%OVER 5,000%'
    """)

    # =================================================================
    # RULE 4: RESTAURANTS (Since you had 18,000 of them - keep them separate)
    # =================================================================
    print("Tagging Restaurants...")
    cursor.execute("""
        UPDATE leads SET category = 'Restaurants'
        WHERE category = 'Uncategorized'
        AND (
            naics_description LIKE '%restaurant%'
            OR naics_description LIKE '%caterer%'
            OR naics_description LIKE '%coffee shop%'
        )
    """)

    conn.commit()

    # =================================================================
    # STEP 3: EXPORT RESULTS
    # =================================================================
    print("\n--- STEP 3: Exporting Excel Files ---")

    # Get counts of what we found
    summary = pd.read_sql("SELECT category, COUNT(*) as count FROM leads GROUP BY category", conn)
    print(summary)

    # Loop through categories and save files
    categories = pd.read_sql("SELECT DISTINCT category FROM leads WHERE category != 'Uncategorized'", conn)

    for cat in categories['category']:
        clean_name = cat.replace(' ', '_')
        print(f"Saving {clean_name}_leads.xlsx...")

        # Select only the columns you likely care about for calling
        df_export = pd.read_sql(f"""
            SELECT contact_name, telephone_number, company_name, city, naics_description, employee_size
            FROM leads
            WHERE category = '{cat}'
        """, conn)

        df_export.to_excel(f"{clean_name}_leads.xlsx", index=False)

    conn.close()
    print("\nDone! Check your folder for the Excel files.")

if __name__ == "__main__":
    run_categorization()