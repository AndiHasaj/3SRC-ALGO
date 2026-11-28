# Valeurs modifiables selon la politique de mots de passe
LONGUEUR_MOT_DE_PASSE = 12
DUREE_VALIDITE_JOURS = 90
ITERATIONS_HASH = 600_000
CARACTERES_SPECIAUX = "!@#$%&*?-_"
CHEMIN_BASE = "hopital.db"
PROFILS = ("super_admin", "admin_regional", "medecin", "patient")
PROFILS_ADMIN = ("super_admin", "admin_regional")
PROFILS_GERES_PAR_REGIONAL = ("medecin", "patient")
#Ajout perso; pas dans la documentation du sujet pour définir le périmètre d'action des rôles
DROITS = ("lecture", "ecriture", "gestion_utilisateurs")
REGIONS = ("Paris", "Marseille", "Rennes", "Grenoble")
MAX_TENTATIVES = 3
