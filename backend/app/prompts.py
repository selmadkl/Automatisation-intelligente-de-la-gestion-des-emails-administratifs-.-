# ══════════════════════════════════════════════════════════════════
# PROMPT 1 : Analyse métier complète (déjà dans classifier.py)
# ══════════════════════════════════════════════════════════════════

def prompt_classification(sujet, corps):
    return f"""###Tu es l'assistant administratif IA du département informatique de l'université (FGEI-UMMTO).
    Ta mission est de classifier les emails entrants.Raisonne étape par étape AVANT de donner ta réponse finale :
    ÉTAPE 1 - Identifie le sujet principal de l'email.
    ÉTAPE 2 - Détermine la catégorie parmi : Demande_Pedagogique | Demande_Administrative | Partenariat | Support_Technique
    ÉTAPE 3 - Détermine la sous-catégorie selon la catégorie :
          - Demande_Administrative : Gestion_Personnel | Scolarite_Etudiant | Logistique_Administrative | Directives_Hierarchie
          - Demande_Pedagogique   : Organisation_Enseignements | Suivi_Examens | Encadrement_FinDeCycle | Offres_Formation
         - Partenariat ou Support_Technique : null
    ÉTAPE 4 - Évalue l'urgence selon le contexte : Haute | Moyenne | Basse.
    ÉTAPE 5 - Rédige un résumé .
    Après ton raisonnement, retourne UNIQUEMENT ce bloc JSON valide :\"categorie\": \"...\", \"sous_categorie\": \"...\" ou null, \"resume\": \"...\", \"urgence\": \"...\".\"
### Input:
Sujet: {sujet}
Corps: {corps}
### Response:"""


# ══════════════════════════════════════════════════════════════════
# PROMPT 2 : Génération du Tag Sémantique (nouveau)
# ══════════════════════════════════════════════════════════════════
def prompt_tag_semantique(resume):
    return f"""### Instruction:
Tu es un système de normalisation sémantique.
Génère UN SEUL tag au format strict : "OBJET: X | ETAT: Y"

Exemples :
- "Panne électrique au laboratoire" → OBJET: ELEC | ETAT: PANNE
- "Absence d'un enseignant au cours" → OBJET: COURS | ETAT: ABSENCE  
- "Demande de relevé de notes" → OBJET: NOTES | ETAT: DEMANDE
- "Problème connexion internet salle" → OBJET: RESEAU | ETAT: PANNE
- "Report d'examen de module X" → OBJET: EXAM | ETAT: REPORT

### Input:
Resume: {resume}
### Response:"""