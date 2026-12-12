# ================================================================
# app.py - TP6 PRAVAN : CRUD-Persons avec Python / Flask
# Toute la logique (Ajout, Suppression, Liste) est exécutée côté SERVEUR.
# Les pages HTML sont générées avec des templates Jinja2.
# ================================================================

# Importation du module Flask (slide 98) ; un module s'importe avec "from ... import ..." (slides 46 à 49)
# render_template : retourne un document HTML du dossier "templates" (slide 113)
# request : donne accès aux champs d'un formulaire envoyé (slide 132)
# redirect / url_for : redirigent le navigateur vers une autre route (complément du cours)
from flask import Flask, render_template, request, redirect, url_for

# Module json de Python : transforme une liste de dictionnaires en JSON (slide 33)
import json

# Instanciation de l'application Flask (slide 99)
app = Flask(__name__)

# ---------------------------------------------------------------
# Variables globales de l'application (portée globale : slides 44 et 45)
# ---------------------------------------------------------------

# Liste de dictionnaires "persons" : chaque dictionnaire a les clés nom, prenom, points
# (listes : slides 26-27 ; dictionnaires : slide 31 ; liste de dictionnaires : slide 32)
persons = [
    {"nom": "nom1", "prenom": "prenom1", "points": 5},
    {"nom": "nom2", "prenom": "prenom2", "points": 10},
    {"nom": "nom3", "prenom": "prenom3", "points": 15},
]

# Nombre de lignes du tableau (variable : slide 24)
lignes = 0

# Total des points (variable : slide 24)
total_points = 0


# ---------------------------------------------------------------
# Fonction utilitaire : recalcule "lignes" et "total_points"
# ---------------------------------------------------------------
def update_summary():
    # "global" est obligatoire pour MODIFIER une variable globale dans une fonction (piège : slide 45)
    global lignes, total_points

    # Nombre de lignes = taille de la liste persons (fonction len)
    lignes = len(persons)

    # On repart de 0 puis on additionne les points de chaque personne
    total_points = 0
    # Boucle for pour parcourir la liste de dictionnaires (slide 38)
    for person in persons:
        # Accès à la valeur d'un dictionnaire par sa clé (slide 31) ; opérateur += (slide 34)
        total_points += person["points"]


# Calcul initial du résumé au démarrage du serveur (appel de fonction : slide 41)
update_summary()


# ---------------------------------------------------------------
# Route "/" : page d'accueil (index.html)
# Le décorateur @app.route associe une route à une fonction (slides 102 à 108)
# ---------------------------------------------------------------
@app.route("/")
def index():
    # Le résumé est recalculé à chaque affichage pour rester cohérent
    update_summary()
    # On retourne un document HTML du dossier "templates" (slides 113 et 116)
    # et on passe les variables au template pour qu'il les affiche avec Jinja (slides 126 et 133)
    return render_template("index.html",
                           persons=persons,
                           lignes=lignes,
                           total_points=total_points)


# ---------------------------------------------------------------
# Route "/formAdd" : affiche la page d'insertion (formAdd.html)
# Route "/addPerson" (en GET) : même page, pour accepter les deux chemins du TP
# Une fonction peut être liée à plusieurs routes (slides 105 et 106)
# ---------------------------------------------------------------
@app.route("/formAdd")
@app.route("/addPerson", methods=["GET"])
def formAdd():
    # Simple affichage du formulaire (aucun message d'erreur au départ)
    return render_template("formAdd.html", erreur="")


# ---------------------------------------------------------------
# Route "/addPerson" en POST : reçoit les données du formulaire et ajoute la personne
# Envoi avec POST : slides 130 à 135
# ---------------------------------------------------------------
@app.route("/addPerson", methods=["POST"])
def addPerson():
    # Récupération des champs du formulaire via request.form (slide 132)
    # .strip() enlève les espaces au début et à la fin
    nom = request.form["nom"].strip()
    prenom = request.form["prenom"].strip()
    points_texte = request.form["points"].strip()

    # Saisie contrôlée (conditions if : slides 35 et 36 ; opérateurs logiques : slide 34)
    # Une valeur reçue d'un formulaire est TOUJOURS du texte, on vérifie donc qu'elle est un entier
    if nom == "" or prenom == "" or not points_texte.lstrip("-").isdigit():
        # Formulaire incomplet : on réaffiche la page avec un message (slides 126 et 133)
        return render_template("formAdd.html", erreur="Formulaire incomplet ou points invalides !")

    # Conversion du texte en entier (int : slide 132)
    points = int(points_texte)

    # Insertion d'un nouveau dictionnaire dans la liste persons (méthode append : slide 27)
    persons.append({"nom": nom, "prenom": prenom, "points": points})

    # Retour à la page d'accueil, qui affichera le tableau mis à jour
    return redirect(url_for("index"))


# ---------------------------------------------------------------
# Route "/formDelete" : affiche la page de suppression (formDelete.html)
# Route "/deletePerson" (en GET) : même page, pour accepter les deux chemins du TP
# ---------------------------------------------------------------
@app.route("/formDelete")
@app.route("/deletePerson", methods=["GET"])
def formDelete():
    return render_template("formDelete.html", erreur="")


# ---------------------------------------------------------------
# Route "/deletePerson" en POST : supprime la personne dont le numéro (id) est saisi
# ---------------------------------------------------------------
@app.route("/deletePerson", methods=["POST"])
def deletePerson():
    # Récupération du champ "id" du formulaire (slide 132)
    id_texte = request.form["id"].strip()

    # Contrôle 1 : le tableau est-il vide ? (condition : slide 35)
    if len(persons) == 0:
        return render_template("formDelete.html", erreur="Le tableau est vide !")

    # Contrôle 2 : l'id doit être un entier (le texte reçu est converti ensuite : slide 132)
    if not id_texte.isdigit():
        return render_template("formDelete.html", erreur="L'ID doit être un nombre entier !")

    # Conversion en entier
    id_ligne = int(id_texte)

    # Contrôle 3 : l'id doit correspondre à une ligne existante (opérateurs de comparaison : slide 34)
    # La ligne n°1 correspond à l'index 0 de la liste (index : slide 26)
    if id_ligne < 1 or id_ligne > len(persons):
        return render_template("formDelete.html", erreur="Aucune ligne n'a le numéro " + str(id_ligne) + " !")

    # Suppression de l'élément de la liste avec pop(index) (modifiable : slide 26)
    persons.pop(id_ligne - 1)

    # Retour à la page d'accueil
    return redirect(url_for("index"))


# ---------------------------------------------------------------
# Route "/dataJson" : affiche le JSON des 3 variables persons, lignes et points
# ---------------------------------------------------------------
@app.route("/dataJson")
def dataJson():
    # Mise à jour du résumé avant d'encoder les données
    update_summary()

    # Dictionnaire regroupant les 3 variables (dictionnaire : slide 31)
    contenu = {
        "data": persons,
        "lignes": lignes,
        "points": total_points
    }

    # Transformation en JSON (slide 33). indent=2 pour un affichage lisible
    texte_json = json.dumps(contenu, indent=2, ensure_ascii=False)

    # On envoie le texte JSON au template dataJson.html (slides 126 et 133)
    return render_template("dataJson.html", texte_json=texte_json)


# ---------------------------------------------------------------
# Lancement du serveur de développement (slide 101)
# Le serveur écoute sur le port 5000 (slide 91)
# ---------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
