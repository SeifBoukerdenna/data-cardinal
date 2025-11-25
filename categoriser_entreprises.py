import sqlite3
import pandas as pd
import os

DB_FILE = 'agency_leads.db'
EXPORT_FOLDER = 'leads'

def categoriser_entreprises():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("--- ÉTAPE 1: Préparation de la base de données ---")
    try:
        cursor.execute("ALTER TABLE leads ADD COLUMN main_category TEXT")
        cursor.execute("ALTER TABLE leads ADD COLUMN sub_category TEXT")
    except sqlite3.OperationalError:
        pass

    cursor.execute("UPDATE leads SET main_category = 'Non-catégorisé', sub_category = NULL")
    conn.commit()

    print("--- ÉTAPE 2: Application des règles de catégorisation ---")

    # FABRICATION
    print("   > Fabrication - Alimentaire...")
    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Alimentaire - Viande/Volaille'
        WHERE (naics_code LIKE '3116%')
           OR (naics_description LIKE '%meat%' AND naics_description LIKE '%process%')
           OR (naics_description LIKE '%poultry%' AND naics_description LIKE '%process%')
           OR (francais_description LIKE '%viande%' AND francais_description LIKE '%transform%')
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Alimentaire - Boulangerie/Surgelé'
        WHERE sub_category IS NULL AND (
            (naics_code LIKE '3118%')
            OR naics_description LIKE '%bakery%' OR francais_description LIKE '%boulangerie%'
            OR naics_description LIKE '%frozen food%' OR francais_description LIKE '%surgele%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Alimentaire - Boissons'
        WHERE sub_category IS NULL AND (
            (naics_code LIKE '3121%')
            OR naics_description LIKE '%beverage%' OR francais_description LIKE '%boisson%'
            OR naics_description LIKE '%brewery%' OR francais_description LIKE '%brasserie%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Alimentaire - Autre'
        WHERE sub_category IS NULL AND (naics_code LIKE '311%' OR naics_code LIKE '312%')
    """)

    print("   > Fabrication - Plastiques/Emballage...")
    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Plastiques - Moulage'
        WHERE (naics_code LIKE '3261%')
           OR naics_description LIKE '%injection%' OR francais_description LIKE '%injection%'
           OR naics_description LIKE '%plastic mold%' OR francais_description LIKE '%moulage plastique%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Plastiques - Emballage'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '326%'
            OR (naics_description LIKE '%plastic%' AND naics_description LIKE '%packag%')
            OR (francais_description LIKE '%plastique%' AND francais_description LIKE '%emballage%')
        )
    """)

    print("   > Fabrication - Métaux...")
    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Métaux - Usinage'
        WHERE naics_code = '332710'
           OR naics_description LIKE '%machine shop%' OR francais_description LIKE '%usinage%'
           OR naics_description LIKE '%metal fab%' OR francais_description LIKE '%fabrication metal%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Métaux - Soudure'
        WHERE sub_category IS NULL AND (
            naics_code = '811310'
            OR naics_description LIKE '%weld%' OR francais_description LIKE '%soudure%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Métaux - Autre'
        WHERE sub_category IS NULL AND (naics_code LIKE '331%' OR naics_code LIKE '332%')
    """)

    print("   > Fabrication - Bois...")
    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Bois - Scieries'
        WHERE naics_code LIKE '3211%'
           OR naics_description LIKE '%sawmill%' OR francais_description LIKE '%scierie%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Bois - Armoires/Menuiserie'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '3219%'
            OR naics_description LIKE '%cabinet%' OR francais_description LIKE '%armoire%'
            OR naics_description LIKE '%millwork%' OR francais_description LIKE '%menuiserie%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Bois - Autre'
        WHERE sub_category IS NULL AND naics_code LIKE '321%'
    """)

    print("   > Fabrication - Autres types...")
    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Électronique'
        WHERE sub_category IS NULL AND (naics_code LIKE '334%' OR naics_code LIKE '335%')
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Imprimerie'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '323%'
            OR naics_description LIKE '%print%' OR francais_description LIKE '%imprimerie%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Chimique'
        WHERE sub_category IS NULL AND naics_code LIKE '325%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Fabrication', sub_category = 'Textile'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '313%' OR naics_code LIKE '314%'
            OR naics_code LIKE '315%' OR naics_code LIKE '316%'
        )
    """)

    # ENTREPOSAGE & LOGISTIQUE
    print("   > Entreposage & Logistique...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Entreposage & Logistique', sub_category = 'Chaîne du froid'
        WHERE naics_code = '493120'
           OR naics_description LIKE '%cold storage%' OR francais_description LIKE '%frigorifique%'
           OR naics_description LIKE '%refrigerat%' OR francais_description LIKE '%refriger%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Entreposage & Logistique', sub_category = 'Transport/Camionnage'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '484%'
            OR naics_description LIKE '%trucking%' OR francais_description LIKE '%camionnage%'
            OR naics_description LIKE '%freight%' OR francais_description LIKE '%fret%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Entreposage & Logistique', sub_category = 'Livraison dernier kilomètre'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '492%'
            OR naics_description LIKE '%courier%' OR francais_description LIKE '%messagerie%'
            OR naics_description LIKE '%delivery%' OR francais_description LIKE '%livraison%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Entreposage & Logistique', sub_category = 'Entrepôt de distribution'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '493%'
            OR naics_description LIKE '%warehouse%' OR francais_description LIKE '%entrepot%'
            OR naics_description LIKE '%distribution%'
        )
    """)

    # RECYCLAGE & DÉCHETS
    print("   > Recyclage & Déchets...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Recyclage & Déchets', sub_category = 'Cours de ferraille'
        WHERE naics_code = '423930'
           OR naics_description LIKE '%scrap%' OR francais_description LIKE '%ferraille%'
           OR naics_description LIKE '%salvage%' OR francais_description LIKE '%recuperation%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Recyclage & Déchets', sub_category = 'Centres de tri'
        WHERE sub_category IS NULL AND (
            naics_code = '562920'
            OR naics_description LIKE '%sorting%' OR francais_description LIKE '%tri%'
            OR naics_description LIKE '%recycl%' OR francais_description LIKE '%recyclage%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Recyclage & Déchets', sub_category = 'Collecte des déchets'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '5621%' OR naics_code LIKE '5622%'
            OR naics_description LIKE '%waste%' OR francais_description LIKE '%dechet%'
            OR naics_description LIKE '%garbage%' OR francais_description LIKE '%ordure%'
        )
    """)

    # PETITE CONSTRUCTION / RÉNOVATION
    print("   > Petite Construction / Rénovation...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Portes/Fenêtres'
        WHERE (naics_code LIKE '23%' OR naics_code LIKE '44%' OR naics_code LIKE '321911') AND (
            naics_description LIKE '%window%' OR francais_description LIKE '%fenetre%'
            OR naics_description LIKE '%door%' OR francais_description LIKE '%porte%'
            OR naics_description LIKE '%glass%' OR francais_description LIKE '%vitre%'
            OR naics_description LIKE '%glazier%' OR francais_description LIKE '%vitrier%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Extérieur - Toiture'
        WHERE sub_category IS NULL AND (
            naics_code = '238160'
            OR naics_description LIKE '%roof%' OR francais_description LIKE '%toiture%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Extérieur - Revêtement'
        WHERE sub_category IS NULL AND (
            naics_code = '238160'
            OR naics_description LIKE '%siding%' OR francais_description LIKE '%revetement%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Extérieur - Autre'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '2381%'
            OR naics_description LIKE '%mason%' OR francais_description LIKE '%maconnerie%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Intérieur - Peinture'
        WHERE sub_category IS NULL AND (
            naics_code = '238320'
            OR naics_description LIKE '%paint%' OR francais_description LIKE '%peintre%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Intérieur - Gypse/Plancher'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '2383%'
            OR naics_description LIKE '%drywall%' OR francais_description LIKE '%gypse%'
            OR naics_description LIKE '%floor%' OR francais_description LIKE '%plancher%'
            OR naics_description LIKE '%tile%' OR francais_description LIKE '%tuile%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Paysagement'
        WHERE sub_category IS NULL AND (
            naics_code = '561730'
            OR naics_description LIKE '%landscap%' OR francais_description LIKE '%paysag%'
            OR naics_description LIKE '%snow remov%' OR francais_description LIKE '%deneigement%'
            OR naics_description LIKE '%lawn%' OR francais_description LIKE '%pelouse%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Petite Construction / Rénovation', sub_category = 'Préfabriqué/Modulaire'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '23%' AND (
                naics_description LIKE '%prefab%' OR francais_description LIKE '%prefab%'
                OR naics_description LIKE '%modular%' OR francais_description LIKE '%modulaire%'
            )
        )
    """)

    # ALIMENTATION INDUSTRIELLE & DISTRIBUTION
    print("   > Alimentation Industrielle & Distribution...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Alimentation Industrielle & Distribution', sub_category = 'Grandes cuisines/Traiteur'
        WHERE naics_code LIKE '7223%'
           OR naics_description LIKE '%caterer%' OR francais_description LIKE '%traiteur%'
           OR (naics_description LIKE '%kitchen%' AND naics_description LIKE '%institutional%')
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Alimentation Industrielle & Distribution', sub_category = 'Grossistes alimentaires'
        WHERE sub_category IS NULL AND (naics_code LIKE '413%' OR naics_code LIKE '424%')
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Alimentation Industrielle & Distribution', sub_category = 'Réemballage/Étiquetage'
        WHERE sub_category IS NULL AND (
            naics_code = '561910'
            OR naics_description LIKE '%packag%' OR francais_description LIKE '%emballage%'
            OR naics_description LIKE '%repack%'
        )
    """)

    # SERVICES INDUSTRIELS
    print("   > Services Industriels...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Services Industriels', sub_category = 'Nettoyage/Conciergerie'
        WHERE naics_code = '561720'
           OR naics_description LIKE '%janitorial%' OR francais_description LIKE '%conciergerie%'
           OR naics_description LIKE '%cleaning%' OR francais_description LIKE '%nettoyage%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Services Industriels', sub_category = 'Buanderie/Linge'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '81233%'
            OR naics_description LIKE '%laundry%' OR francais_description LIKE '%buanderie%'
            OR naics_description LIKE '%linen%' OR francais_description LIKE '%linge%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Services Industriels', sub_category = 'Déménagement'
        WHERE sub_category IS NULL AND (
            naics_code = '484210'
            OR naics_description LIKE '%mover%' OR francais_description LIKE '%demenagement%'
        )
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Services Industriels', sub_category = 'Location équipement'
        WHERE sub_category IS NULL AND (
            naics_code LIKE '5324%'
            OR naics_description LIKE '%rental%' OR francais_description LIKE '%location%'
        )
    """)

    # INDUSTRIEL LÉGER DIVERS
    print("   > Industriel Léger Divers...")

    cursor.execute("""
        UPDATE leads SET main_category = 'Industriel Léger Divers', sub_category = 'Pièces automobiles'
        WHERE naics_code LIKE '415%' OR naics_code LIKE '3363%' OR naics_code LIKE '423120'
           OR naics_description LIKE '%auto part%' OR francais_description LIKE '%pieces auto%'
    """)

    cursor.execute("""
        UPDATE leads SET main_category = 'Industriel Léger Divers', sub_category = 'Grossistes'
        WHERE sub_category IS NULL AND naics_code LIKE '41%'
    """)

    conn.commit()

    # EXPORT
    print(f"\n--- ÉTAPE 3: Exportation vers '{EXPORT_FOLDER}' ---")

    if not os.path.exists(EXPORT_FOLDER):
        os.makedirs(EXPORT_FOLDER)

    # Obtenir toutes les colonnes
    cursor.execute("PRAGMA table_info(leads)")
    all_columns = [row[1] for row in cursor.fetchall()]

    # Résumé
    summary = pd.read_sql("""
        SELECT main_category, sub_category, COUNT(*) as count
        FROM leads
        GROUP BY main_category, sub_category
        ORDER BY main_category, count DESC
    """, conn)

    print("\n" + "="*70)
    print("RÉSUMÉ DE LA CATÉGORISATION")
    print("="*70)
    for cat in summary['main_category'].unique():
        cat_data = summary[summary['main_category'] == cat]
        total = cat_data['count'].sum()
        print(f"\n{cat}: {total:,} entreprises")
        for _, row in cat_data.iterrows():
            if row['sub_category']:
                print(f"  └─ {row['sub_category']}: {row['count']:,}")

    def traduire_taille_entreprise(taille):
        """Traduit les tailles d'entreprise en français"""
        if pd.isna(taille) or taille == '':
            return ''
        taille = str(taille).upper()
        traductions = {
            '1 TO 4': '1 à 4',
            '5 TO 9': '5 à 9',
            '10 TO 19': '10 à 19',
            '20 TO 49': '20 à 49',
            '50 TO 99': '50 à 99',
            '100 TO 249': '100 à 249',
            '250 TO 499': '250 à 499',
            '500 TO 999': '500 à 999',
            '1,000 TO 4,999': '1 000 à 4 999',
            '5,000 TO 9,999': '5 000 à 9 999',
            'OVER 10,000': 'Plus de 10 000',
            'OVER 5,000': 'Plus de 5 000'
        }
        for eng, fr in traductions.items():
            if eng in taille:
                return fr
        return taille

    # Dictionnaire de traduction des colonnes
    traduction_colonnes = {
        'main_category': 'Catégorie principale',
        'sub_category': 'Sous-catégorie',
        'priority_score': 'Score de priorité',
        'company_name': 'Nom de l\'entreprise',
        'contact_name': 'Nom du contact',
        'title': 'Titre',
        'telephone_number': 'Téléphone',
        'fax_number': 'Télécopieur',
        'toll_free': 'Sans frais',
        'email_address': 'Courriel',
        'website_address': 'Site web',
        'address': 'Adresse',
        'city': 'Ville',
        'state': 'Province',
        'postal_code': 'Code postal',
        'employee_size': 'Taille (employés)',
        'sales_volume': 'Volume de ventes',
        'naics_code': 'Code SCIAN',
        'naics_description': 'Description (anglais)',
        'francais_description': 'Description',
        'sic_code': 'Code SIC',
        'year_established': 'Année de fondation',
        'business_status': 'Statut',
        'location_type': 'Type d\'établissement',
        'ticker_symbol': 'Symbole boursier',
        'public_private': 'Public/Privé',
        'parent_company': 'Société mère'
    }

    # Export par catégorie principale
    main_categories = pd.read_sql("""
        SELECT DISTINCT main_category
        FROM leads
        WHERE main_category != 'Non-catégorisé'
    """, conn)

    for cat in main_categories['main_category']:
        clean_filename = cat.replace('/', '-').replace('&', 'et').replace(' ', '_')
        filepath = f"{EXPORT_FOLDER}/{clean_filename}.xlsx"
        print(f"\nExportation de {filepath}...")

        # Sélectionner TOUTES les colonnes
        query = f"SELECT * FROM leads WHERE main_category = ? ORDER BY sub_category, city"
        df_cat = pd.read_sql(query, conn, params=(cat,))

        # Traduire les valeurs
        if 'employee_size' in df_cat.columns:
            df_cat['employee_size'] = df_cat['employee_size'].apply(traduire_taille_entreprise)

        # Traduire les noms de colonnes
        df_cat.rename(columns=traduction_colonnes, inplace=True)

        # Réorganiser: mettre les colonnes françaises importantes en premier
        colonnes_ordre = [
            'Catégorie principale', 'Sous-catégorie', 'Nom de l\'entreprise',
            'Nom du contact', 'Titre', 'Téléphone', 'Courriel', 'Site web',
            'Adresse', 'Ville', 'Province', 'Code postal',
            'Taille (employés)', 'Volume de ventes',
            'Description', 'Code SCIAN', 'Description (anglais)'
        ]

        # Garder seulement les colonnes qui existent
        colonnes_ordre_existantes = [col for col in colonnes_ordre if col in df_cat.columns]
        autres_colonnes = [col for col in df_cat.columns if col not in colonnes_ordre_existantes]
        df_cat = df_cat[colonnes_ordre_existantes + autres_colonnes]

        with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
            df_cat.to_excel(writer, index=False, sheet_name='Prospects')
            worksheet = writer.sheets['Prospects']

            for idx, col in enumerate(df_cat.columns):
                max_len = df_cat[col].astype(str).map(len).max()
                header_len = len(col)
                final_width = min(max(max_len, header_len) + 2, 50)
                worksheet.set_column(idx, idx, final_width)

    conn.close()
    print("\n✅ TERMINÉ!")

if __name__ == "__main__":
    categoriser_entreprises()