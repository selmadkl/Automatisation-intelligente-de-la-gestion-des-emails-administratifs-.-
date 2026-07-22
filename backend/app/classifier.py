import requests
import json
from prompts import prompt_classification
from dotenv import load_dotenv
import os
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL      = os.getenv("OLLAMA_MODEL", "mon-modele-email")

def appel_llm(prompt):
    payload = {
        "model"  : MODEL,
        "prompt" : prompt,
        "stream" : False,
        "format" : "json"
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    return response.json()


def normaliser_cles(d):
    """Convertit toutes les clés en minuscules, sans accents, sans tirets/espaces."""
    import unicodedata
    def normaliser(cle):
        cle = unicodedata.normalize('NFKD', cle).encode('ascii', 'ignore').decode('ascii')
        return cle.lower().replace('-', '_').replace(' ', '_')
    return {normaliser(k): v for k, v in d.items()}

def classifier_email(sujet, corps_nettoye):
    try:
        data       = appel_llm(prompt_classification(sujet, corps_nettoye))
        prediction = json.loads(data["response"])
        print(f"🔎 RAW LLM output: {prediction}")

        prediction_norm = normaliser_cles(prediction)

        final_res = {
            "categorie"     : prediction_norm.get('categorie')      or "Inconnue",
            "sous_categorie": prediction_norm.get('sous_categorie') or "Inconnue",
            "resume"        : prediction_norm.get('resume')         or "Sans résumé",
            "urgence"       : prediction_norm.get('urgence')        or prediction_norm.get('niveau_durgence') or "Moyenne",
        }

        return final_res

    except Exception as e:
        print(f"❌ Erreur parsing JSON : {e}")
        return {
            "categorie"     : "Erreur",
            "sous_categorie": "Erreur",
            "resume"        : "Erreur technique",
            "urgence"       : "Moyenne",
        }