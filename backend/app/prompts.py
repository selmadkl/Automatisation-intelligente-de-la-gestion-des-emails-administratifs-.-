# ══════════════════════════════════════════════════════════════════
# PROMPT 1 : Analyse métier complète (déjà dans classifier.py)
# ══════════════════════════════════════════════════════════════════

def prompt_classification(sujet, corps):
    return f"""###Classifie cet email
### Input:
Sujet: {sujet}
Corps: {corps}
### Response:"""

