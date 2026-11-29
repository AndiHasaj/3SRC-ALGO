#Script SQLite
#Connexion, création de tables, insertion avec 5 fonctions prévues
#Modification et suppression prévues dans un autre script users.py
#Commit réalisé par Noelly sur mon compte Github perso

import sqlite3

import config

CHAMPS_MODIFIABLES = ("prenom", "nom", "profil", "region", "actif")

def connecter():
    """Ouvre la connexion à la base SQLite."""
    connexion = sqlite3.connect(config.CHEMIN_BASE)
    connexion.row_factory = sqlite3.Row  # accès aux colonnes par leur nom
    connexion.execute("PRAGMA foreign_keys = ON")  # active les clés étrangères
    return connexion


def executer(requete, parametres=()):
    """Exécute une requête paramétrée et retourne les lignes lues."""
    connexion = connecter()
    try:
        curseur = connexion.execute(requete, parametres)
        lignes = curseur.fetchall()
        connexion.commit()
        return lignes
    finally:
        connexion.close()


def creer_tables():
    """Crée les tables si elles n'existent pas encore."""
    executer("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL UNIQUE,
            prenom TEXT NOT NULL,
            nom TEXT NOT NULL,
            hash_mdp TEXT NOT NULL,
            sel TEXT NOT NULL,
            date_creation TEXT NOT NULL,
            date_expiration TEXT NOT NULL,
            profil TEXT NOT NULL,
            region TEXT,
            actif INTEGER NOT NULL DEFAULT 1
        )
    """)
    executer("""
        CREATE TABLE IF NOT EXISTS groupes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL UNIQUE,
            droits TEXT
        )
    """)
    executer("""
        CREATE TABLE IF NOT EXISTS appartenances (
            id_utilisateur INTEGER NOT NULL,
            id_groupe INTEGER NOT NULL,
            PRIMARY KEY (id_utilisateur, id_groupe),
            FOREIGN KEY (id_utilisateur) REFERENCES utilisateurs(id),
            FOREIGN KEY (id_groupe) REFERENCES groupes(id)
        )
    """)


def ajouter_utilisateur(login, prenom, nom, hash_mdp, sel,
                        date_creation, date_expiration, profil, region):
    """Insère un utilisateur. Retourne False si le login existe déjà."""
    try:
        executer(
            """INSERT INTO utilisateurs
               (login, prenom, nom, hash_mdp, sel,
                date_creation, date_expiration, profil, region)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (login, prenom, nom, hash_mdp, sel,
             date_creation, date_expiration, profil, region),
        )
        return True
    except sqlite3.IntegrityError:
        return False


def chercher_utilisateur(login):
    """Retourne l'utilisateur (dictionnaire) ou None s'il n'existe pas."""
    lignes = executer("SELECT * FROM utilisateurs WHERE login = ?", (login,))
    if lignes:
        return dict(lignes[0])
    return None


def lister_utilisateurs():
    """Retourne la liste des utilisateurs, sans hash ni sel."""
    lignes = executer(
        """SELECT id, login, prenom, nom, profil, region, actif, date_expiration
           FROM utilisateurs ORDER BY login"""
    )
    return [dict(ligne) for ligne in lignes]


def rechercher_utilisateurs(texte):
    """Utilisateurs dont le login, le prénom ou le nom contient du texte"""
    motif = "%" + texte + "%"
    lignes = executer(
        """SELECT id, login, prenom, nom, profil, region, actif, date_expiration
        FROM utilisateurs
        WHERE login LIKE ? OR prenom LIKE ? OR nom LIKE ?
        ORDER BY login""",
        (motif, motif, motif),
    )
    return [dict(ligne) for ligne in lignes]


    def modifier_champ(login, champ, valeur):
        """Modifie une colonne autorisée. Renvoie False si le champ est refusé"""
        #Un nom de colonne ne peut pas être un paramètre "?"
        #parsé dans une liste blanche avant de l'injecter dans la requête
        if champ not in CHAMPS_MODIFIABLES:
            return False
        executer(f"UPDATE utilisateurs SET {champ} = ? WHERE login = ?",
                (valeur, login))
        return True


def supprimer_utilisateur(login):
    """Supprime l'utilisateur et ses appartenances aux groupes"""
    executer(
        """DELETE FROM appartenances
        WHERE id_utilisateur = (SELECT id FROM utilisateurs WHERE login = ?)""",
        (login,),
    )
    executer ("DELETE FROM utilisateurs WHERE login = ?", (login,))


    ###JE SUIS PAS SURE DE LA SUITE
def ajouter_groupe(nom, droits):
    """Insère un groupe. Retourne False si le nom existe déjà."""
    try:
        executer("INSERT INTO groupes (nom, droits) VALUES (?, ?)", (nom, droits))
        return True
    except sqlite3.IntegrityError:
        return False


def chercher_groupe(nom):
    """Retourne le groupe (dictionnaire) ou None."""
    lignes = executer("SELECT * FROM groupes WHERE nom = ?", (nom,))
    if lignes:
        return dict(lignes[0])
    return None


def lister_groupes():
    lignes = executer("SELECT id, nom, droits FROM groupes ORDER BY nom")
    return [dict(ligne) for ligne in lignes]


def supprimer_groupe(nom):
    """Supprime le groupe et ses appartenances."""
    executer(
        """DELETE FROM appartenances
           WHERE id_groupe = (SELECT id FROM groupes WHERE nom = ?)""",
        (nom,),
    )
    executer("DELETE FROM groupes WHERE nom = ?", (nom,))


def ajouter_membre(login, nom_groupe):
    """Ajoute un utilisateur à un groupe. Retourne False s'il en est déjà membre."""
    try:
        executer(
            """INSERT INTO appartenances (id_utilisateur, id_groupe)
               SELECT u.id, g.id FROM utilisateurs u, groupes g
               WHERE u.login = ? AND g.nom = ?""",
            (login, nom_groupe),
        )
        return True
    except sqlite3.IntegrityError:
        return False


def retirer_membre(login, nom_groupe):
    executer(
        """DELETE FROM appartenances
           WHERE id_utilisateur = (SELECT id FROM utilisateurs WHERE login = ?)
           AND id_groupe = (SELECT id FROM groupes WHERE nom = ?)""",
        (login, nom_groupe),
    )


def lister_membres(nom_groupe):
    lignes = executer(
        """SELECT u.id, u.login, u.prenom, u.nom, u.profil, u.region,
                  u.actif, u.date_expiration
           FROM utilisateurs u
           JOIN appartenances a ON a.id_utilisateur = u.id
           JOIN groupes g ON g.id = a.id_groupe
           WHERE g.nom = ? ORDER BY u.login""",
        (nom_groupe,),
    )
    return [dict(ligne) for ligne in lignes]


def lister_groupes_utilisateur(login):
    lignes = executer(
        """SELECT g.nom, g.droits
           FROM groupes g
           JOIN appartenances a ON a.id_groupe = g.id
           JOIN utilisateurs u ON u.id = a.id_utilisateur
           WHERE u.login = ?""",
        (login,),
    )
    return [dict(ligne) for ligne in lignes]
    
