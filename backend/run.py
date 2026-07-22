from flask import send_from_directory
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import sqlite3
import base64
import io
import db
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import timedelta
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
from dotenv import load_dotenv
load_dotenv()
from werkzeug.security import check_password_hash
import time
import mimetypes

tentatives_login = {"echecs": 0, "bloque_jusqu_a": 0}
MAX_TENTATIVES = 5
DUREE_BLOCAGE = 60
app = Flask(__name__, static_folder="../dashboard/build", static_url_path="/")

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_react(path):
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")
CORS(app)
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=8)
jwt = JWTManager(app)
db.initialiser_bdd()



BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH = os.path.join(BASE_DIR, os.getenv("TOKEN_PATH"))
def get_gmail_service():
    creds = Credentials.from_authorized_user_file(TOKEN_PATH)
    return build("gmail", "v1", credentials=creds)

@app.route('/api/attachments/<message_id>/<attachment_id>/<filename>', methods=['GET'])
@jwt_required()
def get_attachment(message_id, attachment_id, filename):
    try:
        service  = get_gmail_service()
        att_data = service.users().messages().attachments().get(
            userId="me",
            messageId=message_id,
            id=attachment_id
        ).execute()

        data = base64.urlsafe_b64decode(att_data["data"])
        return send_file(
            io.BytesIO(data),
            download_name=filename,
            as_attachment=False
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/attachments/view/<message_id>/<attachment_id>/<filename>', methods=['GET'])
@jwt_required()
def view_attachment(message_id, attachment_id, filename):
    try:
        service  = get_gmail_service()
        att_data = service.users().messages().attachments().get(
            userId="me", messageId=message_id, id=attachment_id
        ).execute()
        data = base64.urlsafe_b64decode(att_data["data"])

        mimetype, _ = mimetypes.guess_type(filename)
        if not mimetype:
            mimetype = "application/octet-stream"

        return send_file(
            io.BytesIO(data),
            download_name=filename,
            as_attachment=False,
            mimetype=mimetype
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/attachments/download/<message_id>/<attachment_id>/<filename>', methods=['GET'])
@jwt_required()
def download_attachment(message_id, attachment_id, filename):
    try:
        service  = get_gmail_service()
        att_data = service.users().messages().attachments().get(
            userId="me", messageId=message_id, id=attachment_id
        ).execute()
        data = base64.urlsafe_b64decode(att_data["data"])
        return send_file(io.BytesIO(data), download_name=filename, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@app.route('/api/reply', methods=['POST'])
@jwt_required()
def send_reply():
    try:
        destinataire = request.form.get('destinataire')
        sujet        = request.form.get('sujet')
        corps        = request.form.get('corps')
        thread_id    = request.form.get('thread_id')
        fichiers     = request.files.getlist('attachments')

        # Construire le message MIME
        msg = MIMEMultipart()
        msg['To']      = destinataire
        msg['Subject'] = f"Re: {sujet}"
        msg.attach(MIMEText(corps, 'plain', 'utf-8'))

        # Ajouter les pièces jointes
        for fichier in fichiers:
            if fichier.filename:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(fichier.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="{fichier.filename}"')
                msg.attach(part)

        # Encoder en base64 pour Gmail API
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()

        service = get_gmail_service()
        body = {'raw': raw}
        if thread_id:
            body['threadId'] = thread_id

        service.users().messages().send(userId='me', body=body).execute()
        return jsonify({'success': True})

    except Exception as e:
        return jsonify({'error': str(e)}), 500
@app.route('/api/emails', methods=['GET'])
@jwt_required()
def get_emails():
    categorie = request.args.get('categorie')
    priorite  = request.args.get('priorite')
    profil    = request.args.get('profil')
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    query  = "SELECT * FROM emails_processed WHERE 1=1"
    params = []
    if categorie:
        query += " AND categorie = ?"
        params.append(categorie)
    if priorite:
        query += " AND priorite_finale = ?"
        params.append(priorite)
    if profil:
        query += " AND profil = ?"
        params.append(profil)
    query += " ORDER BY date_classification DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/emails/<string:message_id>', methods=['GET'])
@jwt_required()         
def get_email(message_id):
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT * FROM emails_processed WHERE message_id = ?",
        (message_id,)
    ).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'Email non trouve'}), 404
    return jsonify(dict(row))
@app.route('/api/emails/<string:message_id>/correction', methods=['PUT'])
@jwt_required()
def corriger_email(message_id):
    data = request.get_json()
    categorie      = data.get('categorie', '').strip()
    sous_categorie = data.get('sous_categorie', '').strip()
    priorite       = data.get('priorite_finale', '').strip()

    conn = sqlite3.connect(db.DB_PATH)
    conn.execute(
        """UPDATE emails_processed
           SET categorie = ?, sous_categorie = ?, priorite_finale = ?,
               source_categorie = 'humain',
               source_sous_categorie = 'humain',
               source_priorite = 'humain'
           WHERE message_id = ?""",
        (categorie, sous_categorie, priorite, message_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/emails/<message_id>', methods=['DELETE'])
@jwt_required()
def supprimer_email(message_id):
    try:
        conn = sqlite3.connect(db.DB_PATH)
        conn.execute("DELETE FROM emails_processed WHERE message_id = ?", (message_id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/stats', methods=['GET'])
@jwt_required()
def get_stats():
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    par_categorie = conn.execute(
        "SELECT categorie, COUNT(*) as total FROM emails_processed GROUP BY categorie"
    ).fetchall()
    par_priorite = conn.execute(
        "SELECT priorite_finale, COUNT(*) as total FROM emails_processed GROUP BY priorite_finale"
    ).fetchall()
    par_profil = conn.execute(
        "SELECT profil, COUNT(*) as total FROM emails_processed GROUP BY profil"
    ).fetchall()
    total = conn.execute("SELECT COUNT(*) as n FROM emails_processed").fetchone()['n']
    conn.close()
    return jsonify({
        'total':         total,
        'par_categorie': [dict(r) for r in par_categorie],
        'par_priorite':  [dict(r) for r in par_priorite],
        'par_profil':    [dict(r) for r in par_profil],
    })
@app.route('/api/recurrents', methods=['GET'])
@jwt_required()
def get_recurrents():
    jours = request.args.get('jours', 15, type=int)
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT * FROM groupes_recurrents
        WHERE derniere_date >= datetime('now', ?)
          AND occurrences >= 2
        ORDER BY occurrences DESC
        """,
        (f'-{jours} days',)
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/recurrents/<int:groupe_id>/emails', methods=['GET'])
@jwt_required()
def get_emails_groupe(groupe_id):
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT message_id, expediteur, sujet, resume,
               priorite_finale, date_classification
        FROM emails_processed
        WHERE groupe_id = ?
        ORDER BY date_classification DESC
        """,
        (groupe_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/expediteurs', methods=['GET'])
@jwt_required()
def get_expediteurs():
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM expediteurs").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])
@app.route('/api/ping', methods=['GET'])
def ping():
    try:
        conn = sqlite3.connect(db.DB_PATH)
        total = conn.execute("SELECT COUNT(*) FROM emails_processed").fetchone()[0]
        conn.close()
        # Vérifier si Ollama répond
        import urllib.request
        urllib.request.urlopen("http://localhost:11434", timeout=2)
        ollama_ok = True
    except:
        ollama_ok = False
    return jsonify({
        "total": total if 'total' in dir() else 0,
        "pipeline_actif": False,
        "ollama_ok": ollama_ok
    })

@app.route('/api/expediteurs', methods=['POST'])
@jwt_required()
def add_expediteur():
    data = request.get_json()
    adresse = data.get('adresse_email', '').strip()
    profil  = data.get('profil', 'Externe').strip()
    nom     = data.get('nom', '').strip()
    if not adresse:
        return jsonify({'error': 'Adresse email requise'}), 400
    try:
        conn = sqlite3.connect(db.DB_PATH)
        conn.execute(
            "INSERT INTO expediteurs (adresse_email, profil, nom) VALUES (?, ?, ?)",
            (adresse, profil, nom)
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Cet email existe déjà'}), 409

@app.route('/api/expediteurs/<string:adresse>', methods=['PUT'])
@jwt_required()
def update_expediteur(adresse):
    data   = request.get_json()
    profil = data.get('profil', '').strip()
    nom    = data.get('nom', '').strip()
    conn   = sqlite3.connect(db.DB_PATH)
    conn.execute(
        "UPDATE expediteurs SET profil = ?, nom = ? WHERE adresse_email = ?",
        (profil, nom, adresse)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/expediteurs/<string:adresse>', methods=['DELETE'])
@jwt_required()
def delete_expediteur(adresse):
    conn = sqlite3.connect(db.DB_PATH)
    conn.execute("DELETE FROM expediteurs WHERE adresse_email = ?", (adresse,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/thread/<thread_id>', methods=['GET'])

def get_thread(thread_id):
    try:
        service = get_gmail_service()
        thread  = service.users().threads().get(
            userId='me',
            id=thread_id,
            format='full'
        ).execute()

        # Récupérer l'adresse Gmail de l'utilisateur
        profile     = service.users().getProfile(userId='me').execute()
        mon_email   = profile.get('emailAddress', '').lower()

        messages = []
        for msg in thread.get('messages', []):
            headers = {h['name']: h['value'] for h in msg['payload'].get('headers', [])}
            corps   = ""

            # Extraire corps — cherche dans parts récursivement
            def extraire_corps(payload):
                if payload.get('mimeType') == 'text/plain':
                    data = payload.get('body', {}).get('data', '')
                    if data:
                        return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                for part in payload.get('parts', []):
                    result = extraire_corps(part)
                    if result:
                        return result
                return ""

            corps = extraire_corps(msg['payload']).strip()

            # Extraire pièces jointes du message
            pjs = []
            for part in msg['payload'].get('parts', []):
                filename      = part.get('filename')
                attachment_id = part.get('body', {}).get('attachmentId')
                if filename and attachment_id:
                    pjs.append({
                        'nom':           filename,
                        'type':          part.get('mimeType', 'application/octet-stream'),
                        'attachment_id': attachment_id
                    })

            expediteur = headers.get('From', '')
            est_moi    = mon_email in expediteur.lower()

            messages.append({
                'id':         msg['id'],
                'de':         expediteur,
                'a':          headers.get('To', '—'),
                'sujet':      headers.get('Subject', 'Sans objet'),
                'date':       headers.get('Date', '—'),
                'corps':      corps,
                'est_moi':    est_moi,
                'pjs':        pjs,
            })

        return jsonify({'messages': messages, 'mon_email': mon_email})

    except Exception as e:
        return jsonify({'error': str(e)}), 500
# Dans app.py


@app.route('/api/login', methods=['POST'])
def login():
    maintenant = time.time()

    if maintenant < tentatives_login["bloque_jusqu_a"]:
        attente = int(tentatives_login["bloque_jusqu_a"] - maintenant)
        return jsonify({
            'success': False,
            'message': f"Trop de tentatives. Réessayez dans {attente} secondes."
        }), 429

    data  = request.get_json()
    email = data.get('email', '').strip()
    pwd   = data.get('password', '')

    email_attendu = os.getenv("DASHBOARD_EMAIL")
    hash_attendu  = os.getenv("DASHBOARD_PASSWORD_HASH")

    if email == email_attendu and hash_attendu and check_password_hash(hash_attendu, pwd):
        tentatives_login["echecs"] = 0
        token = create_access_token(identity=email)
        return jsonify({
            'success': True,
            'access_token': token,
            'user': {'email': email, 'nom': 'Chef de Département'}
        })

    tentatives_login["echecs"] += 1
    if tentatives_login["echecs"] >= MAX_TENTATIVES:
        tentatives_login["bloque_jusqu_a"] = maintenant + DUREE_BLOCAGE
        tentatives_login["echecs"] = 0
        return jsonify({
            'success': False,
            'message': "Trop de tentatives échouées. Compte bloqué temporairement."
        }), 429

    return jsonify({'success': False, 'message': 'Email ou mot de passe incorrect.'}), 401
if __name__ == '__main__':
    app.run(debug=True, port=5000)
    