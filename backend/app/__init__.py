migrations = [
    "ALTER TABLE emails_processed ADD COLUMN source_categorie TEXT DEFAULT 'ia'",
    "ALTER TABLE emails_processed ADD COLUMN source_sous_categorie TEXT DEFAULT 'ia'",
    "ALTER TABLE emails_processed ADD COLUMN source_urgence TEXT DEFAULT 'ia'",
]
for sql in migrations:
    try:
        conn.execute(sql)
        conn.commit()
    except Exception:
        pass  # colonne déjà existante