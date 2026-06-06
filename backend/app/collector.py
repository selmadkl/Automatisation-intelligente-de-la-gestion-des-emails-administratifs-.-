import os
import time
from dotenv import load_dotenv
from simplegmail import Gmail

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

dotenv_path = os.path.join(BASE_DIR, '..', '.env')
load_dotenv(dotenv_path)

# On déclare les chemins ICI, en dehors de la fonction
path_secret = os.path.join(BASE_DIR, '..', os.getenv("CLIENT_SECRET_PATH"))
path_token = os.path.join(BASE_DIR, '..', os.getenv("TOKEN_PATH"))

def lancer_pipeline_react(db, traiter_email_complet):
    try:
        gmail = Gmail(client_secret_file=path_secret, creds_file=path_token)
        print("✅ Connexion Gmail API : OK")
    except Exception as e:
        print(f"❌ Erreur d'initialisation Gmail : {e}")
        return

    while True:
        try:
            messages = gmail.get_unread_inbox()
            
            if not messages:
                print("😴 Aucun nouveau mail. Attente...")
            else:
                for msg in messages:
                    try:
                        corps = msg.plain if msg.plain else ""
                        success = traiter_email_complet(msg, corps)
                        if success:
                            msg.mark_as_read()
                            print(f"✅ Mail {msg.id} traité et marqué comme lu.")
                    except Exception as e:
                        print(f"⚠️ Erreur sur le mail {msg.id} : {e}")
                        
            time.sleep(20)

        except Exception as e:
            print(f"⚠️ Erreur : {e}")
            if "token" in str(e).lower() or "invalid" in str(e).lower() or "credentials" in str(e).lower():
                print("🔄 Token expiré, réauthentification...")
                if os.path.exists(path_token):
                    os.remove(path_token)
                gmail = Gmail(client_secret_file=path_secret, creds_file=path_token)
            else:
                print("🔄 Reconnexion dans 10 secondes...")
                time.sleep(10)