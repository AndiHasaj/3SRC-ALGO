import config
import database
import passwords

#Nb d'échecs permis par tentative de login (remis à zéro après une connexion réussie)
echecs = {}

def connecter(login, mot_de_passe):
    """retourne (True, utilisateur) ou (False, message d'erreur)"""
    if echecs.get(login, 0) >= config.MAX_TENTATIVES:
        return False, "Accès refusé : trop d'échecs pendant la connexion"

    utilisateur = database.chercher_utilisateur(login)
    if utilisateur is None or not passwords.verifier_mot_de_passe(
            mot_de_passe, utilisateur["hash_mdp"], utilisateur["sel"]):
        echecs[login] = echecs.get(login, 0) + 1
        return False, "Login ou mot de passe incorrect"

    if not utilisateur["actif"]:
        return False, "compte désactivé"
    if passwords.est_expire(utilisateur["date_expiration"]):
        return False, "Mot de passe expiré"
    if utilisateur["profil"] not in config.PROFILS_ADMIN:
        return False, "Accès réservé aux admins"

    echecs.pop(login, None)
    utilisateur.pop("hash_mdp")
    utilisateur.pop("sel")
    return True, utilisateur

def peut_gerer(admin, profil_cible, region_cible):
    """Vrai si l'admin connecté peut gérer un compte de ce profil et de cette région"""
    if admin["profil"] == "super_admin":
        return True
    if admin["profil"] ==  "admin_regional":
        return (profil_cible in config.PROFILS_GERES_PAR_REGIONAL
                and region_cible == admin["region"])
        return False

def utilisateurs_visibles(admin, utilisateurs):
    """Garde uniquement les comptes qui peuvent être gérés par l'admin"""
    return [u for u in utilisateurs
            if peut_gerer(admin, u["profil"], u["region"])]

def peut_gerer_login(admin, login):
    """Vrai si l'admin peut gérer ce compte (jamais son propre compte):"""
    if login == admin["login"]:
        return False
    cible = database.chercher_utilisateur(login)
    if cible is None:
        return False
    return peut_gerer(admin, cible["profil"], cible["region"])

def peut_modifier(admin, login, champ, valeur):
    """Contrôle avant modif du compte et son état après modif"""
    if not peut_gerer_login(admin, login):
        return False
    cible = database.chercher_utilisateur(login)
    profil = valeur if champ == "profil" else cible["profil"]
    region = valeur if champ == "region" else cible["region"]
    return peut_gerer(admin, profil, region)

def peut_gerer_groupes(admin):
    """création et suppression de groupes : super admin uniquement"""
    ##pas dans le cours c moi qui l'ai ajouté
    return admin["profil"] == "super_admin"