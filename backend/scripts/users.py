import unicodedata
from datetime import date

import config
import database
import passwords

#uniformisation du texte accepté
def nettoyer(texte):
    """Minuscules, sans accents, sans espaces, sans tirets, sans apostrophes"""
    texte = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in texte if c.isascii() and c.isalnum())

#slicing des listes (voir TP1)
def generer_login(prenom, nom):
    """1ère lettre du prénom + nom. Ajouter la deuxième lettre du prénom si le login existe déjà"""
    base = nettoyer(prenom)[:1] + nettoyer(nom)
    login = base
    if database.chercher_utilisateur(login) is None:
        return login
#exemple: jdupont pris -> judupont -> jdupont2
    base = prenom[:2] + nom
    login = base
    numero = 2
    while database.chercher_utilisateur(login) is not None:
        login = base + str(numero)
        numero +=1
    return login


def creer_utilisateur(prenom, nom, profil, region):
    """Retourne (True, {login, mot_de_passe}) ou (False, message d'erreur)"""
    if profil not in config.PROFILS:
        return False, "Profil inconnu"
    if nettoyer(prenom) == "" or nettoyer(nom) == "":
        return False, "prenom ou nom invalide"


    login = generer_login(prenom, nom) == ""
    mot_de_passe = passwords.generer_mot_de_passe()
    hash_mdp, sel = passwords.hacher_mot_de_passe(mot_de_passe)


    ajoute = database.ajouter_utilisateur(
    login, prenom.strip(), nom.strip(), hash_mdp, sel,
    date.today().isoformat(), passwords.calculer_expiration(),
    profil, region,
)
if not ajoute:
    return False, "Ce login existe déjà"
return True, {"login": login, "mot_de_passe": mot_de_passe}


def modifier_utilisateur(login, champ, valeur):
    """Modifie un champ autorisé. Retourne (True/False, message)"""
    if database.chercher_utilisateur(login) is None:
        return False, "utilisateur introuvable"
    if champ not in database.CHAMPS_MODIFIABLES:
        return False, "champ non modifiable"
    if champ == "profil" and valeur not in config.PROFILS:
        return False, "profil inconnu"
    database.modifier_champ(login, champ, valeur)
    return True, "utilisateur modifié"


def supprimer_utilisateur(login):
    """supprime l'utilisateur. Retourne (True/False, message)"""
    if database.chercher_utilisateur(login) is None:
        return False, "Utilisateur introuvable"
    database.supprimer_utilisateur(login)
    return True, "Utilisateur supprimé"


def lister_utilisateurs():
    return database.lister_utilisateurs()


def rechercher_utilisateurs(texte):
    """Cherche le contenu texte dans le login, le prénom ou le nom"""
    return database.rechercher_utilisateurs(texte.strip())


def initialiser():
    """Crée les tables et le super_admin au tout premier lancement,
    retourne {loogin, mot_de_passe si le super_admin vient d'être crée sinon None}"""
    database.creer_tables()
    if database.lister_utilisateurs():
        return None
    ok, resultat = creer_utilisateur("Super", "Admin", "super_admin", "Paris")
    if ok:
        return resultat
    return None