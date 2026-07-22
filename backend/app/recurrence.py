import chromadb
from sentence_transformers import SentenceTransformer
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))

CHROMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..',
    os.getenv("CHROMA_PATH", "database/chroma_db")
)

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(
    name="emails_embeddings",
    metadata={"hnsw:space": "cosine"}
)

model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-mpnet-base-v2")

SEUIL_SIMILARITE = 0.65
FENETRE_JOURS    = int(os.getenv("FENETRE_JOURS", "15"))


def embed_text(sujet, resume):
    texte = " ".join(filter(None, [sujet.strip(), resume.strip()]))
    return model.encode(texte).tolist()

def ajouter_embedding(id_email, sujet, resume, date):
    collection.add(
        ids=[str(id_email)],
        embeddings=[embed_text(sujet, resume)],
        documents=[f"{sujet} {resume}".strip()],
        metadatas=[{"date": date}]
    )


def chercher_fondateur(sujet, resume, id_email_actuel, jours=FENETRE_JOURS):
    """
    Cherche le plus ANCIEN email similaire dans la fenêtre.
    Retourne (id_fondateur, nb_similaires) ou (None, 0).
    """
    total = collection.count()
    if total == 0:
        return None, 0

    k = min(total, 10)
    embedding    = embed_text(sujet, resume)
    date_limite  = datetime.now() - timedelta(days=jours)

    try:
        results = collection.query(
            query_embeddings=[embedding],
            n_results=k
        )
    except Exception as e:
        logger.error(f"ChromaDB erreur : {e}")
        return None, 0

    candidats = []
    for i, doc_id in enumerate(results['ids'][0]):
        if doc_id == str(id_email_actuel):
            continue

        date_str = results['metadatas'][0][i].get("date", "")
        if not date_str:
            continue

        try:
            date_dt = datetime.fromisoformat(date_str)
        except ValueError:
            logger.warning(f"Date invalide pour {doc_id} : {date_str}")
            continue

        if date_dt < date_limite:
            continue

        similarite = 1 - results['distances'][0][i]
        logger.debug(f"DEBUG → ID: {doc_id} | Similarité: {round(similarite * 100, 2)}%")

        if similarite >= SEUIL_SIMILARITE:
            candidats.append({
                "id"        : doc_id,
                "date"      : date_dt,
                "similarite": round(similarite * 100, 2)
            })

    if not candidats:
        return None, 0

    # Le fondateur = le plus ancien
    fondateur = min(candidats, key=lambda x: x["date"])
    logger.info(f"Fondateur : {fondateur['id']} (sim={fondateur['similarite']}%)")
    return fondateur["id"], len(candidats)


def analyser_recurrence(id_email, sujet, resume, date):
    """
    1. Cherche le fondateur AVANT ajout
    2. Ajoute l'embedding APRÈS
    3. Retourne est_recurrent, nb_similaires, id_fondateur
    """
    id_fondateur, nb_similaires = chercher_fondateur(sujet, resume, id_email_actuel=id_email)
    ajouter_embedding(id_email, sujet, resume, date)

    est_recurrent = id_fondateur is not None

    return {
        "est_recurrent": est_recurrent,
        "nb_similaires": nb_similaires,
        "id_fondateur" : id_fondateur if est_recurrent else str(id_email)
    }