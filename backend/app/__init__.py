# reset_total.py
import sqlite3

DB_PATH = "C:\\Users\\dehbi\\OneDrive\\Bureau\\PFE M2\\backend\\database\\emails_pfe.db"

conn = sqlite3.connect(DB_PATH)
conn.executescript('''
    DELETE FROM emails_processed;
    DELETE FROM groupes_recurrents;
    DELETE FROM sqlite_sequence WHERE name='groupes_recurrents';
''')
conn.commit()
conn.close()
print("✅ BDD vidée.")