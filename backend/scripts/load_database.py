# --------------------------------------------------------------------------------------------------------------------------
# ----------------------------------[ Script de chargement de la base de données ]------------------------------------------
# --------------------------------------------------------------------------------------------------------------------------

# ⚠ CE CODE N'EST PLUS SUPPORTÉ PAR CE PROJET. D'AUTRES MOYENS ONT ÉTÉ DÉPLOYÉS, CE CODE N'A DONC PLUS D'INCIDENCE SUR LE ⚠
# ⚠ PROJET.                                                                                                               ⚠

# ZONE D'IMPORTATION

import random, os, sys
import mysql.connector
from mysql.connector import Error

# ZONE DE CODE

def server_connection(host_name, user_name, user_password):
    connection = None
    try:
        connection = mysql.connector.connect(
            host = host_name,
            user = user_name,
            passwd = user_password
        )
        print("Connexion réussie.")
    except Error as err:
        print(f"Error: '{err}'")
    return connection
