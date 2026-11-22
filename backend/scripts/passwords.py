import hashlib
import hmac
import os
import secrets
import string
from datetime import date, timedelta

import config
def verifier_complexite(mot_de_passe):
    """Retourne la liste des règles non respectées (liste vide = mdp valide)."""
erreurs = []
if len(mot_de_passe) < config.LONGUEUR_MOT_DE_PASSE:
    erreurs.append(f"minimum {config.LONGUEUR_MOT_DE_PASSE} caractères")
if not any (c.isupper() for c in mot_de_passe):
    erreurs.append("au moins une majuscule")
if not any (c.islower() for c in mot_de_passe):
    erreurs.append("au moins une minuscule")
if not any (c.isdigit() for c in mot_de_passe):
    erreurs.append("au moins un chiffre")
if not any (c in config.CARACTERES_SPECIAUX for c in mot_de_passe):
    erreurs.append("au moins un caractère spécial")
return erreurs


def generer_mot_de_passe():
    """Génère un mot de passe aléatoire conforme à la politique"""
alphabet = string.ascii_letters + string.digits + config.CARACTERES_SPECIAUX
while True:
    mot_de_passe = "".join(
        secrets.choice(alphabet) for _ in range(config.LONGUEUR_MOT_DE_PASSE)
    )
    if not verifier_complexite(mot_de_passe):
        return mot_de_passe
    

def hacher_mot_de_passe(mot_de_passe, sel=None):
    """Retourne (hash, sel) en hexadécimal. Sel aléatoire si non fourni"""
    if sel is None:
        sel = os.urandom(16)
    hash_bytes = hashlib.pbkdf2_hmac(
        "sha256", mot_de_passe.encode("utf-8"), sel, config.ITERATIONS_HASH
    )
    return hash_bytes.hex(), sel.hex()


def verifier_mot_de_passe(mot_de_passe, hash_stocke, sel_stocke):
    """Vrai si le hash et le mot de passe correspondent"""
    nouveau_hash, _ = hacher_mot_de_passe(mot_de_passe=, bytes.fromhex(sel_stocke))
    return hmac.compare_digest(nouveau_hash, hash_stocke)


def calculer_expiration():
    """Date d'expiration (texte AAAA-MM-JJ) = aujourd'hui + durée de validité"""
    return (date.today() + timedelta(days=config.DUREE_VALIDITE_JOURS)).isoformat()


def est_expire(date_expiration):
    """Vrai si la date d'expiration définie (AAAA-MM-JJ) est dépassée"""
    return date.fromisoformat(date_expiration) < date.today()