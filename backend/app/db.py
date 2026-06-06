import sqlite3
from datetime import datetime
import json
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, '..', os.getenv("DB_PATH"))


def initialiser_bdd():
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS groupes_recurrents (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            id_fondateur  TEXT UNIQUE,
            sujet         TEXT,
            occurrences   INTEGER DEFAULT 1,
            premiere_date TEXT,
            derniere_date TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS emails_processed (
            message_id          TEXT PRIMARY KEY,
            thread_id           TEXT,
            expediteur          TEXT,
            sujet               TEXT,
            profil              TEXT,
            conformite          TEXT,
            categorie           TEXT,
            sous_categorie      TEXT,
            resume              TEXT,
            urgence_llm         TEXT,
            priorite_finale     TEXT,
            score_priorite      REAL,
            attachments         TEXT,
            est_recurrent       INTEGER DEFAULT 0,
            nb_similaires       INTEGER DEFAULT 0,
            groupe_id           INTEGER REFERENCES groupes_recurrents(id),
            date_classification TEXT DEFAULT (datetime('now')),
            source_categorie     TEXT DEFAULT 'IA',
            source_sous_categorie TEXT DEFAULT 'IA',
            source_priorite      TEXT DEFAULT 'IA'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expediteurs (
            adresse_email TEXT PRIMARY KEY,
            nom           TEXT,
            profil        TEXT DEFAULT 'Externe'
        )
    ''')

    conn.commit()
    conn.close()
    

def upsert_groupe_recurrent(id_fondateur: str, sujet: str, date: str) -> int:
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO groupes_recurrents (id_fondateur, sujet, occurrences, premiere_date, derniere_date)
        VALUES (?, ?, 1, ?, ?)
        ON CONFLICT(id_fondateur) DO UPDATE SET
            occurrences   = occurrences + 1,
            derniere_date = excluded.derniere_date
    ''', (id_fondateur, sujet, date, date))

    conn.commit()

    groupe_id = cursor.execute(
        "SELECT id FROM groupes_recurrents WHERE id_fondateur = ?",
        (id_fondateur,)
    ).fetchone()[0]

    conn.close()
    return groupe_id

#a supprimer en bas 
def mail_deja_traite(message_id: str) -> bool:
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM emails_processed WHERE message_id = ?",
        (message_id,)
    )
    existe = cursor.fetchone() is not None
    conn.close()
    return existe


def sauvegarder_final(msg_id, thread_id, sender, subject,
                      profil_info, res_llm, priorite_info,
                      attachments=None, est_recurrent=0,
                      nb_similaires=0, groupe_id=None):
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR IGNORE INTO emails_processed
        (message_id, thread_id, expediteur, sujet, profil, conformite,
         categorie, sous_categorie, resume, urgence_llm,
         priorite_finale, score_priorite, attachments,
         est_recurrent, nb_similaires, groupe_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        msg_id, thread_id, sender, subject,
        profil_info['profil'], profil_info['conformite'],
        res_llm['categorie'], res_llm['sous_categorie'],
        res_llm['resume'], res_llm['urgence'],
        priorite_info['priorite'], priorite_info['score'],
        json.dumps(attachments) if attachments else None,
        est_recurrent, nb_similaires, groupe_id
    ))
    conn.commit()
    conn.close()


def charger_groupes(jours: int = 30) -> list:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute('''
        SELECT id, id_fondateur, sujet, occurrences,
               premiere_date, derniere_date
        FROM groupes_recurrents
        WHERE derniere_date >= datetime('now', ?)
        ORDER BY occurrences DESC
    ''', (f'-{jours} days',)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_emails_groupe(groupe_id: int) -> list:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute('''
        SELECT message_id, expediteur, sujet,
               priorite_finale, date_classification
        FROM emails_processed
        WHERE groupe_id = ?
        ORDER BY date_classification DESC
    ''', (groupe_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]