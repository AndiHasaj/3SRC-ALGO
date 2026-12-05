# --------------------------------------------------------------------------------------------------------------------------
# ---------------------------------------[ Script de chargement des classes ]-----------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------

# ⚠ CE CODE N'EST PLUS SUPPORTÉ PAR CE PROJET. D'AUTRES MOYENS ONT ÉTÉ DÉPLOYÉS, CE CODE N'A DONC PLUS D'INCIDENCE SUR LE ⚠
# ⚠ PROJET.                                                                                                               ⚠

# NOTE : Les données mises ci-dessous sont actuellement des placeholders pour la base de données à venir.

class User:
    """
    Classe utilisateur. L'utilisateur ne peut rien faire lors de la création de son compte, celui-ci doit être vérifié par un administrateur du réseau.

    ATTRIBUTS (5) : 'id' -> Identifiant numérique de l'utilisateur.
                    'name' -> Nom de l'utilisateur.
                    'username' -> Pseudo de l'utilisateur, via l'outil "uname_builder".
                    'group' -> Groupe de travail de l'utilisateur.
                                   [ None : Groupe non assigné. ]
                    'validated' -> Validation de l'utilisateur.
                                   [ False : Utilisateur non validé, compte présent mais inactif. ]
                                   [ True : Utilisateur validé, compte prêt à l'emploi. ]
    """
    def __init__(identifiant, nom_complet):
        self.id = identifiant
        self.name = nom_complet
        self.username = uname_builder(nom_complet)
        self.group = None
        self.validated = False

class Administrator:
    """
    Classe administrateur. L'administrateur n'a pas de vérification de compte implémenté actuellement, on part du constat que si celui-ci existe, l'administrateur
    est habilité, une mesure de sécurité sera mise en place.

    ATTRIBUTS (3+) : 'id' -> Identifiant numérique de l'utilisateur.
                    'name' -> Nom de l'utilisateur.
                    'username' -> Pseudo de l'utilisateur, via l'outil "uname_builder".
    """
    def __init__(identifiant, nom_complet):
        self.id = identifiant
        self.name = nom_complet
        self.username = uname_builder(nom_complet)
        
