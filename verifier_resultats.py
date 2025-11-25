import sqlite3
import pandas as pd

DB_FILE = 'agency_leads.db'

def verifier_resultats():
    conn = sqlite3.connect(DB_FILE)

    # Total des entreprises
    total = pd.read_sql("SELECT COUNT(*) as count FROM leads", conn).iloc[0]['count']
    categorise = pd.read_sql("SELECT COUNT(*) as count FROM leads WHERE main_category != 'Non-catégorisé'", conn).iloc[0]['count']
    non_categorise = total - categorise

    print("\n" + "="*70)
    print("RÉSUMÉ DE LA CATÉGORISATION")
    print("="*70)
    print(f"Total d'entreprises:    {total:,}")
    print(f"Catégorisées:          {categorise:,} ({categorise/total*100:.1f}%)")
    print(f"Non-catégorisées:      {non_categorise:,} ({non_categorise/total*100:.1f}%)")
    print("="*70)

    # Distribution par catégorie
    print("\nDISTRIBUTION PAR CATÉGORIE:")
    print("-" * 70)

    categories = pd.read_sql("""
        SELECT main_category, COUNT(*) as count
        FROM leads
        GROUP BY main_category
        ORDER BY count DESC
    """, conn)

    for _, row in categories.iterrows():
        pct = row['count']/total*100
        print(f"{row['main_category']:45} {row['count']:>8,} ({pct:>5.1f}%)")

    # Top sous-catégories
    print("\n" + "="*70)
    print("TOP 20 SOUS-CATÉGORIES:")
    print("-" * 70)

    sous_categories = pd.read_sql("""
        SELECT main_category, sub_category, COUNT(*) as count
        FROM leads
        WHERE sub_category IS NOT NULL
        GROUP BY main_category, sub_category
        ORDER BY count DESC
        LIMIT 20
    """, conn)

    for _, row in sous_categories.iterrows():
        print(f"{row['main_category']:30} > {row['sub_category']:30} {row['count']:>6,}")

    # Exemples par catégorie
    print("\n" + "="*70)
    print("EXEMPLES (1 ENTREPRISE PAR SOUS-CATÉGORIE):")
    print("="*70)

    categories_list = pd.read_sql("""
        SELECT DISTINCT main_category, sub_category
        FROM leads
        WHERE main_category != 'Non-catégorisé' AND sub_category IS NOT NULL
        ORDER BY main_category, sub_category
        LIMIT 30
    """, conn)

    for _, cat_row in categories_list.iterrows():
        exemple = pd.read_sql("""
            SELECT company_name, city, naics_description
            FROM leads
            WHERE main_category = ? AND sub_category = ?
            LIMIT 1
        """, conn, params=(cat_row['main_category'], cat_row['sub_category']))

        if not exemple.empty:
            print(f"\n[{cat_row['main_category']}] > {cat_row['sub_category']}")
            print(f"  └─ {exemple.iloc[0]['company_name']} ({exemple.iloc[0]['city']})")
            print(f"     {exemple.iloc[0]['naics_description']}")

    conn.close()

if __name__ == "__main__":
    verifier_resultats()