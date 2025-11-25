import sqlite3
import pandas as pd

DB_FILE = 'agency_leads.db'

def calculer_priorites():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("Ajout de la colonne de priorité...")
    try:
        cursor.execute("ALTER TABLE leads ADD COLUMN priority_score INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass

    cursor.execute("UPDATE leads SET priority_score = 0")

    print("Calcul des scores de priorité...\n")

    # POINTAGE PAR CATÉGORIE (0-40 points)
    # Niveau 1: Catégories OR (40 pts)
    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 40
        WHERE main_category IN (
            'Fabrication',
            'Recyclage & Déchets',
            'Entreposage & Logistique'
        )
    """)

    # Niveau 2: Catégories ARGENT (30 pts)
    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 30
        WHERE main_category IN (
            'Petite Construction / Rénovation',
            'Alimentation Industrielle & Distribution',
            'Services Industriels'
        )
    """)

    # Niveau 3: Catégories BRONZE (20 pts)
    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 20
        WHERE main_category = 'Industriel Léger Divers'
    """)

    # POINTAGE PAR TAILLE (0-30 points)
    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 30
        WHERE employee_size LIKE '%20 TO 49%'
           OR employee_size LIKE '%50 TO 99%'
           OR employee_size LIKE '%100 TO 249%'
    """)

    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 20
        WHERE employee_size LIKE '%10 TO 19%'
           OR employee_size LIKE '%250 TO 499%'
    """)

    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 10
        WHERE employee_size LIKE '%5 TO 9%'
           OR employee_size LIKE '%500 TO 999%'
    """)

    # POINTAGE PAR LOCALISATION (0-20 points)
    villes_majeures = [
        'MONTREAL', 'LAVAL', 'LONGUEUIL', 'QUEBEC',
        'GATINEAU', 'SHERBROOKE', 'TROIS-RIVIERES',
        'DRUMMONDVILLE', 'SAINT-JEAN-SUR-RICHELIEU',
        'GRANBY', 'SAINT-HYACINTHE', 'BOUCHERVILLE',
        'TERREBONNE', 'BLAINVILLE'
    ]

    for ville in villes_majeures:
        cursor.execute(f"""
            UPDATE leads SET priority_score = priority_score + 20
            WHERE UPPER(city) LIKE '%{ville}%'
        """)

    # BONUS INFO DE CONTACT (0-10 points)
    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 5
        WHERE email_address IS NOT NULL AND email_address != ''
    """)

    cursor.execute("""
        UPDATE leads SET priority_score = priority_score + 5
        WHERE telephone_number IS NOT NULL AND telephone_number != ''
    """)

    conn.commit()

    # EXPORT TOP 100
    print("="*70)
    print("TOP 100 PROSPECTS PRIORITAIRES")
    print("="*70)

    top_100 = pd.read_sql("""
        SELECT *
        FROM leads
        WHERE main_category != 'Non-catégorisé'
        ORDER BY priority_score DESC, employee_size DESC
        LIMIT 100
    """, conn)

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

    # Traduire les valeurs
    if 'employee_size' in top_100.columns:
        top_100['employee_size'] = top_100['employee_size'].apply(traduire_taille_entreprise)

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

    # Traduire les colonnes
    top_100_traduit = top_100.rename(columns=traduction_colonnes)

    # Réorganiser: mettre les colonnes importantes en premier
    colonnes_ordre = [
        'Score de priorité', 'Catégorie principale', 'Sous-catégorie',
        'Nom de l\'entreprise', 'Nom du contact', 'Titre',
        'Téléphone', 'Courriel', 'Site web',
        'Ville', 'Province', 'Adresse', 'Code postal',
        'Taille (employés)', 'Volume de ventes',
        'Description', 'Code SCIAN', 'Description (anglais)'
    ]

    colonnes_ordre_existantes = [col for col in colonnes_ordre if col in top_100_traduit.columns]
    autres_colonnes = [col for col in top_100_traduit.columns if col not in colonnes_ordre_existantes]
    top_100_traduit = top_100_traduit[colonnes_ordre_existantes + autres_colonnes]

    # Afficher aperçu
    colonnes_apercu = ['Score de priorité', 'Nom de l\'entreprise', 'Ville', 'Catégorie principale', 'Sous-catégorie']
    if all(col in top_100_traduit.columns for col in colonnes_apercu):
        print(top_100_traduit[colonnes_apercu].to_string(index=False))

    # Sauvegarder en Excel avec TOUTES les colonnes traduites
    output_file = 'TOP_100_PROSPECTS_PRIORITAIRES.xlsx'
    with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer:
        top_100_traduit.to_excel(writer, index=False, sheet_name='Top 100')
        worksheet = writer.sheets['Top 100']

        for idx, col in enumerate(top_100_traduit.columns):
            max_len = top_100_traduit[col].astype(str).map(len).max()
            header_len = len(col)
            final_width = min(max(max_len, header_len) + 2, 50)
            worksheet.set_column(idx, idx, final_width)

    print(f"\n✅ Sauvegardé: {output_file}")

    # Distribution des scores
    print("\n" + "="*70)
    print("DISTRIBUTION DES SCORES")
    print("="*70)

    distribution = pd.read_sql("""
        SELECT
            CASE
                WHEN priority_score >= 80 THEN '80-100 (CHAUD)'
                WHEN priority_score >= 60 THEN '60-79 (TIÈDE)'
                WHEN priority_score >= 40 THEN '40-59 (FROID)'
                ELSE '0-39 (IGNORER)'
            END as plage_score,
            COUNT(*) as nombre
        FROM leads
        WHERE main_category != 'Non-catégorisé'
        GROUP BY plage_score
        ORDER BY plage_score DESC
    """, conn)

    print(distribution.to_string(index=False))

    conn.close()

if __name__ == "__main__":
    calculer_priorites()