import sqlite3
import pandas as pd
import os

DB_FILE = 'agency_leads.db'
EXPORT_FOLDER = 'leads'

def run_match_and_export():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("--- STEP 1: Resetting Categories ---")
    try:
        cursor.execute("ALTER TABLE leads ADD COLUMN main_category TEXT")
        cursor.execute("ALTER TABLE leads ADD COLUMN sub_category TEXT")
    except sqlite3.OperationalError:
        pass

    # Reset
    cursor.execute("UPDATE leads SET main_category = 'Uncategorized', sub_category = NULL")

    print("--- STEP 2: Applying Hierarchy Rules ---")

    # ==============================================================================
    # 1. RECYCLING & WASTE
    # ==============================================================================
    print("   > Tagging Recycling...")
    cursor.execute("""
        UPDATE leads SET main_category = 'Recycling & Waste', sub_category = 'Scrap yards'
        WHERE naics_code = '423930'
           OR naics_description LIKE '%scrap%' OR francais_description LIKE '%ferraille%'
           OR naics_description LIKE '%junk%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Recycling & Waste', sub_category = 'Waste collection'
        WHERE naics_code LIKE '5621%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Recycling & Waste', sub_category = 'Recycling'
        WHERE sub_category IS NULL AND (
            naics_code = '562920'
            OR naics_description LIKE '%recycl%' OR francais_description LIKE '%recycl%'
            OR naics_description LIKE '%recovery%' OR francais_description LIKE '%recuperation%'
        )
    """)

    # ==============================================================================
    # 2. MANUFACTURING
    # ==============================================================================
    print("   > Tagging Manufacturing...")

    # Food
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Food'
        WHERE (naics_code LIKE '311%' OR naics_code LIKE '312%')
           OR (naics_code LIKE '11%' AND (
               naics_description LIKE '%process%' OR francais_description LIKE '%transform%'
               OR naics_description LIKE '%manufact%' OR francais_description LIKE '%fabric%'
               OR naics_description LIKE '%bakery%' OR francais_description LIKE '%boulangerie%'
           ))
    """)
    # Plastics
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Plastics'
        WHERE (naics_code LIKE '326%')
           OR (naics_description LIKE '%plastic%' OR francais_description LIKE '%plastique%')
           OR (naics_description LIKE '%mold%' OR francais_description LIKE '%moulage%')
           OR (naics_description LIKE '%polymer%')
    """)
    # Metal
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Metal'
        WHERE (naics_code LIKE '331%' OR naics_code LIKE '332%')
           OR (naics_description LIKE '%machine shop%' OR francais_description LIKE '%usinage%')
           OR (naics_description LIKE '%weld%' OR francais_description LIKE '%soudure%')
           OR (naics_description LIKE '%steel%' OR francais_description LIKE '%acier%')
    """)
    # Wood
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Wood'
        WHERE (naics_code LIKE '321%')
           OR (naics_description LIKE '%wood%' OR francais_description LIKE '%bois%')
           OR (naics_description LIKE '%sawmill%' OR francais_description LIKE '%scierie%')
           OR (naics_description LIKE '%cabinet%' OR francais_description LIKE '%armoire%')
           OR (naics_description LIKE '%millwork%' OR francais_description LIKE '%menuiserie%')
    """)
    # Electronics
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Electronics'
        WHERE naics_code LIKE '334%' OR naics_code LIKE '335%'
    """)
    # Printing
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Printing'
        WHERE naics_code LIKE '323%'
           OR naics_description LIKE '%print%' OR francais_description LIKE '%imprimerie%'
    """)
    # Chemical
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Chemical'
        WHERE naics_code LIKE '325%'
    """)
    # Textile
    cursor.execute("""
        UPDATE leads SET main_category = 'Manufacturing', sub_category = 'Textile'
        WHERE naics_code LIKE '313%' OR naics_code LIKE '314%'
           OR naics_code LIKE '315%' OR naics_code LIKE '316%'
    """)

    # ==============================================================================
    # 3. SMALL CONSTRUCTION / RENOVATION
    # ==============================================================================
    print("   > Tagging Small Construction...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Small Construction / Renovation', sub_category = 'Doors/windows'
        WHERE (naics_code LIKE '23%' OR naics_code LIKE '44%') AND (
            naics_description LIKE '%window%' OR francais_description LIKE '%fenetre%'
            OR naics_description LIKE '%door%' OR francais_description LIKE '%porte%'
            OR naics_description LIKE '%glass%' OR francais_description LIKE '%vitre%'
            OR naics_description LIKE '%glazier%' OR francais_description LIKE '%vitrier%'
        )
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Small Construction / Renovation', sub_category = 'Landscaping'
        WHERE naics_code = '561730'
           OR naics_description LIKE '%landscap%' OR francais_description LIKE '%paysag%'
           OR naics_description LIKE '%snow%' OR francais_description LIKE '%neige%'
           OR naics_description LIKE '%lawn%' OR francais_description LIKE '%pelouse%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Small Construction / Renovation', sub_category = 'Exterior renovation'
        WHERE naics_code LIKE '2381%'
           OR naics_description LIKE '%roof%' OR francais_description LIKE '%toiture%'
           OR naics_description LIKE '%mason%' OR francais_description LIKE '%maconnerie%'
           OR naics_description LIKE '%siding%' OR francais_description LIKE '%revetement%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Small Construction / Renovation', sub_category = 'Interior renovation'
        WHERE naics_code LIKE '2383%'
           OR naics_description LIKE '%paint%' OR francais_description LIKE '%peintre%'
           OR naics_description LIKE '%drywall%' OR francais_description LIKE '%gypse%'
           OR naics_description LIKE '%floor%' OR francais_description LIKE '%plancher%'
           OR naics_description LIKE '%tile%' OR francais_description LIKE '%tuile%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Small Construction / Renovation', sub_category = 'Prefab'
        WHERE naics_code LIKE '23%' AND (
            naics_description LIKE '%prefab%' OR francais_description LIKE '%prefab%'
        )
    """)

    # ==============================================================================
    # 4. WAREHOUSING & LOGISTICS
    # ==============================================================================
    print("   > Tagging Warehousing...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Warehousing & Logistics', sub_category = 'Cold chain'
        WHERE naics_code = '493120'
           OR naics_description LIKE '%cold storage%' OR francais_description LIKE '%frigorifique%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Warehousing & Logistics', sub_category = 'Freight'
        WHERE naics_code LIKE '484%'
           OR naics_description LIKE '%trucking%' OR francais_description LIKE '%camionnage%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Warehousing & Logistics', sub_category = 'Last-mile'
        WHERE naics_code LIKE '492%'
           OR naics_description LIKE '%courier%' OR francais_description LIKE '%messagerie%'
           OR naics_description LIKE '%delivery%' OR francais_description LIKE '%livraison%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Warehousing & Logistics', sub_category = 'Distribution'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '493%'
            OR naics_description LIKE '%warehouse%' OR francais_description LIKE '%entrepot%'
            OR naics_description LIKE '%distribution%'
        )
    """)

    # ==============================================================================
    # 5. INDUSTRIAL FOOD & DISTRIBUTION
    # ==============================================================================
    print("   > Tagging Industrial Food...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Industrial Food & Distribution', sub_category = 'Large kitchens'
        WHERE naics_code LIKE '7223%'
           OR naics_description LIKE '%caterer%' OR francais_description LIKE '%traiteur%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Industrial Food & Distribution', sub_category = 'Food wholesalers'
        WHERE naics_code LIKE '413%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Industrial Food & Distribution', sub_category = 'Repack / labeling'
        WHERE naics_code = '561910'
           OR naics_description LIKE '%packag%' OR francais_description LIKE '%emball%'
    """)

    # ==============================================================================
    # 6. INDUSTRIAL SERVICES
    # ==============================================================================
    print("   > Tagging Industrial Services...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Industrial Services', sub_category = 'Laundry'
        WHERE naics_code LIKE '81233%'
           OR naics_description LIKE '%laundry%' OR francais_description LIKE '%buanderie%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Industrial Services', sub_category = 'Cleaning'
        WHERE naics_code = '561720'
           OR naics_description LIKE '%janitorial%' OR francais_description LIKE '%conciergerie%'
           OR naics_description LIKE '%cleaning%' OR francais_description LIKE '%nettoyage%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Industrial Services', sub_category = 'Moving'
        WHERE naics_code = '484210'
           OR naics_description LIKE '%mover%' OR francais_description LIKE '%demenagement%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Industrial Services', sub_category = 'Equipment rental'
        WHERE naics_code LIKE '5324%'
    """)

    # ==============================================================================
    # 7. LIGHT INDUSTRIAL MISC
    # ==============================================================================
    print("   > Tagging Misc Industrial...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Light Industrial Misc.', sub_category = 'Auto parts'
        WHERE naics_code LIKE '415%' OR naics_code LIKE '3363%'
           OR naics_description LIKE '%auto part%' OR francais_description LIKE '%pieces auto%'
    """)
    cursor.execute("""
        UPDATE leads SET main_category = 'Light Industrial Misc.', sub_category = 'Wholesalers'
        WHERE main_category = 'Uncategorized' AND naics_code LIKE '41%'
    """)

    conn.commit()

    # ==============================================================================
    # STEP 3: FORMATTED EXPORT (The Fix for Numbers/Excel)
    # ==============================================================================
    print(f"\n--- STEP 3: Exporting Formatted Files to '{EXPORT_FOLDER}' ---")

    if not os.path.exists(EXPORT_FOLDER):
        os.makedirs(EXPORT_FOLDER)

    main_categories = pd.read_sql("""
        SELECT DISTINCT main_category
        FROM leads
        WHERE main_category != 'Uncategorized'
    """, conn)

    # Columns we want in the final file
    # Adjust these to match your database column names exactly
    export_cols = [
        'sub_category',
        'company_name',
        'contact_name',
        'title',
        'telephone_number',
        'email_address',
        'website_address',
        'city',
        'address',
        'postal_code',
        'employee_size',
        'sales_volume',
        'naics_description',
        'francais_description'
    ]

    for cat in main_categories['main_category']:
        clean_filename = cat.replace('/', '-').replace('&', 'and').replace(' ', '_')
        filepath = f"{EXPORT_FOLDER}/{clean_filename}.xlsx"
        print(f"   Formatting and Saving {filepath}...")

        # Get Data
        query = f"SELECT {', '.join(export_cols)} FROM leads WHERE main_category = ? ORDER BY sub_category, city"
        df_cat = pd.read_sql(query, conn, params=(cat,))

        # Use ExcelWriter to format columns
        with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
            df_cat.to_excel(writer, index=False, sheet_name='Leads')

            worksheet = writer.sheets['Leads']

            # Iterate through columns to set width
            for idx, col in enumerate(df_cat.columns):
                # Find max length of data in this column
                max_len = df_cat[col].astype(str).map(len).max()
                header_len = len(col)

                # Set width to max data length (capped at 50 to avoid massive cols)
                final_width = min(max(max_len, header_len) + 2, 50)

                worksheet.set_column(idx, idx, final_width)

    conn.close()
    print("\n✅ SUCCESS! Files are formatted and ready for Numbers.")

if __name__ == "__main__":
    run_match_and_export()