import sys
import re
from werkzeug.security import generate_password_hash


def mot_de_passe_valide(mdp):
    if len(mdp) < 8:
        return False, "Le mot de passe doit contenir au moins 8 caractères."
    if not re.search(r"[A-Z]", mdp):
        return False, "Le mot de passe doit contenir au moins une majuscule."
    if not re.search(r"[a-z]", mdp):
        return False, "Le mot de passe doit contenir au moins une minuscule."
    if not re.search(r"[0-9]", mdp):
        return False, "Le mot de passe doit contenir au moins un chiffre."
    return True, ""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python generate_hash.py 'Admin1234'")
        sys.exit(1)

    mdp = sys.argv[1]
    valide, message = mot_de_passe_valide(mdp)
    if not valide:
        print(f"Mot de passe refusé : {message}")
        sys.exit(1)

    print(generate_password_hash(mdp))