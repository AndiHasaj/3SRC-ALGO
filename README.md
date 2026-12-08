# Projet management utilisateurs PythonAD

Outil de management écrit en Python pour créer des utilisateurs, des groupes et des permissions associées. Chaque élément est modifiable et manageable par des administrateurs et tout est enregistré
dans une base de données SQLite. Tout enregistrement d'utilisateur se fait par des profils administrateurs.

## Fonctionnalités à ce jour

- Créer des utilisateurs
- Supprimer des utilisateurs
- Ajouter des utilisateurs à un groupe
- Vérifier la complexité des mots de passe
- Vérifier la disponibilité des identifiants

## Profils et droits

| Profil | Peut se connecter ? | Peut gérer |
|---|---|---|
| Super-Admin | Accès total | Toute l'infrastructure |
| Admin Régional | Peut se connecter à l'utilitaire et la DB | Peut gérer les utilisateurs de sa région via PROFILS_ADMIN |
| Médecin | Pas d'accès à l'utilitaire | Ne peut pas gérer les autres utilisateurs, prévu uniquement de pouvoir consulter les dossiers médicaux |
| Patient | Pas d'accès à l'utilitaire | Ne peux pas gérer d'utilisateurs, ne peut pas gérer la DB, ne peut pas consulter les dossiers médicaux |

## Structure du projet
```
```

| Script | Rôle |
|---|---|
| `main.py` | Appelle tous les autres scripts et lance l'outil |
| `menu.py` | Visuel et fonctionnement du menu de l'outil, interface utilisateur côté script |
| `auth.py` | Authentification et vérification utilisateurs |
| `users.py` | Enregistrement des utilisateurs, création du nom |
| `groups.py` | Script de gestion d'attribution des groupes contenant des droits définis |
| `passwords.py` | Fonctionnement des mots de passe et de leur gestion par l'outil avec chiffrement, détecte leur validité |
| `database.py` | La base de données, gestion des utilisateurs et des tables |
| `config.py` | Fichier contenant toutes les variables appelées par les différents modules |

## Sécurité

- **Mots de passe** : Seul le hashage est enregistré, le mot de passe n'est affiché qu'une seule fois pour ne pas enregistrer de mdp en clair.
      Dans users.creer_utilisateur et database.ajouter_utilisateur on peut voir qu'il n'y a que le sel enregistré, pas de colonne de mdp en clair.
  Si la base fuite, il n'y a aucun mdp d'enregistré en dur dedans.
  
- **Hachage et sel** : pbkdf2_hmac avec SHA-256, un sel aléatoire de 16 octets (os.urandom), un nombre d'itérations réglable, une comparaison avec hmac.compare_digest.
Le sel donne deux hash différents pour deux mots de passe identiques.
Les itérations rendent chaque essai d'un attaquant plus lent. compare_digest évite de laisser filtrer des informations par le temps de comparaison
  
- **Génération** : secrets.choice à la place de random, puis une boucle qui recommence tant que le mot de passe ne respecte pas les règles.
  random est prévisible (il est fait pour les jeux ou les simulations), alors que secrets est conçu pour la sécurité (check doc Python officielle)
  
- **SQL** : les valeurs passent toujours en paramètres ?. Le nom de colonne ne peut pas être un ?, donc il est vérifié dans la liste CHAMPS_MODIFIABLES avant d'être inséré dans la requête
cela empêche l'injection SQL, où un utilisateur saisit du SQL à la place d'un nom
  
- **Connexion** : blocage après MAX_TENTATIVES échecs, puis compte actif, mot de passe non expiré, profil admin. Le message d'erreur est le même quand le login n'existe pas et quand le mot de passe est faux.
  le blocage freine les essais en série, et le message identique ne dit pas à un attaquant quels logins existent déjà.
  A noter : les échecs sont comptés en mémoire (echecs = {}), donc relancer l'outil les remet à zéro.

## Installation

```bash
Commandes pour cloner, créer l'environnement virtuel, installer
```
Requis : un environnement de code, Python 3 ;
Repository : https://github.com/AndiHasaj/3SRC-ALGO ;

git clone (url) ;
cd (dossier du projet) ;

- Pour créer un environnement virtuel : python3 -m venv venv ;
venv\Scripts\activate ;

source venv/bin/activate (linux seulement) ;

L'environnement virtuel va isoler le projet du reste de la machine, et dans le .gitignore on a déjà placé venv/ en prévision

## Utilisation

```bash
python3 main.py
```

`main.py` appelle `menu.lancer()`. L'outil se manipule uniquement avec des menus numérotés : on tape le numéro puis Entrée.

### Premier lancement

Si la base est vide, l'outil crée un super admin et affiche son login et son mot de passe **une seule fois**. Il faut les noter immédiatement.

### Connexion

L'outil demande le login puis le mot de passe (la saisie du mot de passe n'est pas affichée). Après `MAX_TENTATIVES` échecs, l'accès est refusé. Seuls les profils admin peuvent se connecter.

### Menu principal

| Option | Action |
|---|---|
| 1 | Créer un utilisateur |
| 2 | Modifier un utilisateur |
| 3 | Supprimer un utilisateur (confirmation `o/n`) |
| 4 | Lister les utilisateurs |
| 5 | Rechercher un utilisateur (login, prénom ou nom) |
| 6 | Menu Groupes |
| 0 | Quitter |

**Créer** : saisir prénom et nom, choisir un profil dans la liste, puis la région (choix libre pour le super admin ; pour un admin régional, c'est automatiquement sa région). Le login est généré, le mot de passe est affiché une seule fois.

**Modifier** : saisir le login, choisir le champ (prénom, nom, profil, région ou état actif/désactivé), puis la nouvelle valeur.

**Lister et rechercher** : seuls les comptes que l'admin connecté a le droit de gérer sont affichés (login, nom, profil, région, état, date d'expiration).

### Menu Groupes

| Option | Action | Réservé au super admin |
|---|---|---|
| 1 | Créer un groupe (droits accordés un par un, `o/n`) | oui |
| 2 | Supprimer un groupe | oui |
| 3 | Lister les groupes et leurs droits | non |
| 4 | Ajouter un membre | non |
| 5 | Retirer un membre | non |
| 6 | Lister les membres d'un groupe | non |
| 0 | Retour | non |

Ajouter et retirer un membre ne fonctionne que sur les comptes du périmètre de l'admin.


## Tests réalisés

| Test | Résultat |
|---|---|
| test d'initialisation | erreur au démarrage, syntaxe |
| test de création utilisateur | erreur de chargement de certains modules |

## Limites connues

- pendant la connexion les échecs sont comptés en mémoire (echecs = {}), donc relancer l'outil les remet à zéro
- l'outil n'a pas vraiment de puissante base de données dédiée pour enregistrer ses utilisateurs (type MariaDB ou Postgre par exemple)
- l'itération des hash n'est pas stockée quelque part ; elle doit pourtant être la même entre la création du compte et la vérification. (vérifier_mot_de_passe) ne retrouvera plus les hash déjà enregistrés il faut donc le figer ou stocker le nombre d'itérations avec chaque hash.
- il est possible de bloquer un admin en entrant 3 fois un mauvais mot de passe lors de leur connexion, donc un utilisateur malveillant récupérant un nom d'utilisateur peut exploiter cette faille
