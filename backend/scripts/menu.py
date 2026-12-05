import getpass

import auth
import config
import groups
import users

MSG_PERIMETRE = "Utilisateur introuvable ou hors de votre périmètre."


def saisir(message):
    return input(message).strip()


def choisir(message, choix):
    """Affiche une liste numérotée, retourne l'élément choisi (None si invalide)."""
    print(message)
    for numero, element in enumerate(choix, start=1):
        print(f"  {numero}. {element}")
    reponse = saisir("Votre choix : ")
    if reponse.isdigit() and 1 <= int(reponse) <= len(choix):
        return choix[int(reponse) - 1]
    print("Choix invalide.")
    return None


def afficher_utilisateurs(liste):
    if not liste:
        print("Aucun utilisateur.")
    for u in liste:
        etat = "actif" if u["actif"] else "désactivé"
        print(f"{u['login']:<15} {u['prenom']} {u['nom']} | {u['profil']} | "
              f"{u['region'] or '-'} | {etat} | expire le {u['date_expiration']}")


# ---------- Utilisateurs ----------

def action_creer(admin):
    prenom = saisir("Prénom : ")
    nom = saisir("Nom : ")
    profil = choisir("Profil :", config.PROFILS)
    if profil is None:
        return
    if admin["profil"] == "super_admin":
        region = choisir("Région :", config.REGIONS)
        if region is None:
            return
    else:
        region = admin["region"]
    if not auth.peut_gerer(admin, profil, region):
        print("Vous n'avez pas le droit de créer ce type de compte.")
        return
    ok, resultat = users.creer_utilisateur(prenom, nom, profil, region)
    if ok:
        print("Compte créé.")
        print("Login :", resultat["login"])
        print("Mot de passe :", resultat["mot_de_passe"])
        print("Notez-le maintenant : il ne sera plus affiché.")
    else:
        print(resultat)


def action_modifier(admin):
    login = saisir("Login à modifier : ")
    champ = choisir("Champ à modifier :", users.CHAMPS_MODIFIABLES)
    if champ is None:
        return
    if champ == "profil":
        valeur = choisir("Nouveau profil :", config.PROFILS)
    elif champ == "region":
        valeur = choisir("Nouvelle région :", config.REGIONS)
    elif champ == "actif":
        etat = choisir("État du compte :", ("actif", "désactivé"))
        valeur = None if etat is None else (1 if etat == "actif" else 0)
    else:
        valeur = saisir("Nouvelle valeur : ")
    if valeur is None or valeur == "":
        print("Modification annulée.")
        return
    if not auth.peut_modifier(admin, login, champ, valeur):
        print(MSG_PERIMETRE)
        return
    print(users.modifier_utilisateur(login, champ, valeur)[1])


def action_supprimer(admin):
    login = saisir("Login à supprimer : ")
    if not auth.peut_gerer_login(admin, login):
        print(MSG_PERIMETRE)
        return
    if saisir(f"Supprimer {login} ? (o/n) : ").lower() != "o":
        print("Suppression annulée.")
        return
    print(users.supprimer_utilisateur(login)[1])


def action_lister(admin):
    afficher_utilisateurs(
        auth.utilisateurs_visibles(admin, users.lister_utilisateurs()))


def action_rechercher(admin):
    texte = saisir("Texte à chercher (login, prénom ou nom) : ")
    afficher_utilisateurs(
        auth.utilisateurs_visibles(admin, users.rechercher_utilisateurs(texte)))


# ---------- Groupes ----------

def saisir_droits():
    droits = []
    for droit in config.DROITS:
        if saisir(f"Accorder '{droit}' ? (o/n) : ").lower() == "o":
            droits.append(droit)
    return droits


def choisir_groupe():
    noms = [groupe["nom"] for groupe in groups.lister_groupes()]
    if not noms:
        print("Aucun groupe.")
        return None
    return choisir("Groupe :", noms)


def action_creer_groupe(admin):
    if not auth.peut_gerer_groupes(admin):
        print("Réservé au super admin.")
        return
    nom = saisir("Nom du groupe : ")
    print(groups.creer_groupe(nom, saisir_droits())[1])


def action_supprimer_groupe(admin):
    if not auth.peut_gerer_groupes(admin):
        print("Réservé au super admin.")
        return
    nom = choisir_groupe()
    if nom is not None:
        print(groups.supprimer_groupe(nom)[1])


def action_lister_groupes(admin):
    liste = groups.lister_groupes()
    if not liste:
        print("Aucun groupe.")
    for groupe in liste:
        print(f"{groupe['nom']} : {', '.join(groupe['droits']) or 'aucun droit'}")


def action_ajouter_membre(admin):
    nom_groupe = choisir_groupe()
    if nom_groupe is None:
        return
    login = saisir("Login du membre : ")
    if not auth.peut_gerer_login(admin, login):
        print(MSG_PERIMETRE)
        return
    print(groups.ajouter_membre(login, nom_groupe)[1])


def action_retirer_membre(admin):
    nom_groupe = choisir_groupe()
    if nom_groupe is None:
        return
    login = saisir("Login du membre : ")
    if not auth.peut_gerer_login(admin, login):
        print(MSG_PERIMETRE)
        return
    print(groups.retirer_membre(login, nom_groupe)[1])


def action_lister_membres(admin):
    nom_groupe = choisir_groupe()
    if nom_groupe is not None:
        afficher_utilisateurs(
            auth.utilisateurs_visibles(admin, groups.lister_membres(nom_groupe)))


def menu_groupes(admin):
    while True:
        print("\n--- Groupes ---")
        print("1. Créer un groupe")
        print("2. Supprimer un groupe")
        print("3. Lister les groupes")
        print("4. Ajouter un membre")
        print("5. Retirer un membre")
        print("6. Lister les membres d'un groupe")
        print("0. Retour")
        choix = saisir("Votre choix : ")
        if choix == "1":
            action_creer_groupe(admin)
        elif choix == "2":
            action_supprimer_groupe(admin)
        elif choix == "3":
            action_lister_groupes(admin)
        elif choix == "4":
            action_ajouter_membre(admin)
        elif choix == "5":
            action_retirer_membre(admin)
        elif choix == "6":
            action_lister_membres(admin)
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


# ---------- Connexion et menu principal ----------

def connexion():
    """Retourne l'admin connecté, ou None après trop d'échecs."""
    for _ in range(config.MAX_TENTATIVES):
        login = saisir("Login : ")
        mot_de_passe = getpass.getpass("Mot de passe : ")
        ok, resultat = auth.connecter(login, mot_de_passe)
        if ok:
            return resultat
        print(resultat)
    return None


def menu_principal(admin):
    while True:
        print(f"\n=== American Hospital - {admin['login']} ({admin['profil']}) ===")
        print("1. Créer un utilisateur")
        print("2. Modifier un utilisateur")
        print("3. Supprimer un utilisateur")
        print("4. Lister les utilisateurs")
        print("5. Rechercher un utilisateur")
        print("6. Groupes")
        print("0. Quitter")
        choix = saisir("Votre choix : ")
        if choix == "1":
            action_creer(admin)
        elif choix == "2":
            action_modifier(admin)
        elif choix == "3":
            action_supprimer(admin)
        elif choix == "4":
            action_lister(admin)
        elif choix == "5":
            action_rechercher(admin)
        elif choix == "6":
            menu_groupes(admin)
        elif choix == "0":
            print("Au revoir.")
            return
        else:
            print("Choix invalide.")


def lancer():
    premier = users.initialiser()
    if premier is not None:
        print("Premier lancement : super admin créé.")
        print("Login :", premier["login"])
        print("Mot de passe :", premier["mot_de_passe"])
        print("Notez-le maintenant : il ne sera plus affiché.")
    admin = connexion()
    if admin is None:
        print("Accès refusé.")
        return
    menu_principal(admin)
