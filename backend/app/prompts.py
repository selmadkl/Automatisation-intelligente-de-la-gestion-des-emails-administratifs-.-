# ══════════════════════════════════════════════════════════════════
# PROMPT 1 : Analyse métier complète (déjà dans classifier.py)
# ══════════════════════════════════════════════════════════════════

def prompt_classification(sujet, corps):
    return f"""###Tu es un classificateur d'emails universitaires (FGEI-UMMTO).
Réponds UNIQUEMENT avec le bloc JSON ci-dessous, sans explication, sans raisonnement.

Règles STRICTES :
- categorie : choisir EXACTEMENT parmi : Demande_Administrative | Demande_Pedagogique | Support_Technique | Partenariat
- sous_categorie :
    * Si Demande_Administrative → OBLIGATOIRE parmi : Gestion_Personnel | Scolarite_Etudiant | Logistique_Administrative | Directives_Hierarchie
    * Si Demande_Pedagogique → OBLIGATOIRE parmi : Organisation_Enseignements | Suivi_Examens | Encadrement_FinDeCycle | Offres_Formation
    * Si Support_Technique ou Partenariat → null OBLIGATOIRE
- urgence : choisir EXACTEMENT parmi : Haute | Moyenne | Basse
- resume : 1 phrase courte en français

Sujet : __SUJET__
Corps : __CORPS__

Retourne UNIQUEMENT ce JSON :
{"categorie": "...", "sous_categorie": "..." ou null, "resume": "...", "urgence": "..."}
### Input:
Sujet: {sujet}
Corps: {corps}
### Response:"""

