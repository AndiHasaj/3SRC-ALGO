import config
import database


def vers_liste(droits_texte):
    """'a,b' -> ['a', 'b'] ; texte vide -> []."""
    if droits_texte:
        return droits_texte.split(",")
    return []


def creer_groupe(nom, droits):
    """droits : liste de droits. Retourne (True/False, message)."""
    nom = nom.strip()
    if nom == "":
        return False, "Nom de groupe vide."
    for droit in droits:
        if droit not in config.DROITS:
            return False, "Droit inconnu : " + droit
    if not database.ajouter_groupe(nom, ",".join(droits)):
        return False, "Ce groupe existe déjà."
    return True, "Groupe créé."


def supprimer_groupe(nom):
    if database.chercher_groupe(nom) is None:
        return False, "Groupe introuvable."
    database.supprimer_groupe(nom)
    return True, "Groupe supprimé."


def lister_groupes():
    """Retourne les groupes, avec 'droits' sous forme de liste."""
    groupes = database.lister_groupes()
    for groupe in groupes:
        groupe["droits"] = vers_liste(groupe["droits"])
    return groupes


def ajouter_membre(login, nom_groupe):
    if database.chercher_utilisateur(login) is None:
        return False, "Utilisateur introuvable."
    if database.chercher_groupe(nom_groupe) is None:
        return False, "Groupe introuvable."
    if not database.ajouter_membre(login, nom_groupe):
        return False, "Déjà membre de ce groupe."
    return True, "Membre ajouté."


def retirer_membre(login, nom_groupe):
    logins = [m["login"] for m in database.lister_membres(nom_groupe)]
    if login not in logins:
        return False, "Cet utilisateur n'est pas membre du groupe."
    database.retirer_membre(login, nom_groupe)
    return True, "Membre retiré."


def lister_membres(nom_groupe):
    return database.lister_membres(nom_groupe)


def droits_utilisateur(login):
    """Union des droits de tous les groupes de l'utilisateur."""
    droits = set()
    for groupe in database.lister_groupes_utilisateur(login):
        droits.update(vers_liste(groupe["droits"]))
    return sorted(droits)
