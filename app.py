import requests
import json

# Adresse de notre serveur Flask local
BASE_URL = "http://127.0.0.1:8080"
headers = {"Content-Type": "application/json"}

# Fonction générale pour créer n'importe quel patient
def creer_patient(nom, prenom, genre, date_naissance):
    patient = {
        "resourceType": "Patient",
        "name": [{"use": "official", "family": nom, "given": [prenom]}],
        "gender": genre,
        "birthDate": date_naissance
    }
    reponse = requests.post(BASE_URL + "/Patient",
                            headers=headers,
                            data=json.dumps(patient))
    print("code reponse :", reponse.status_code)

    if reponse.status_code == 201:
        patient_id = reponse.json()["id"]
        print("patient cree ! id :", patient_id)
        # Sauvegarde de l'ID pour les étapes suivantes
        with open("patient_id.txt", "w") as f:
            f.write(patient_id)
        return patient_id
    else:
        print("erreur :", reponse.text)
        return None

# Appel de la fonction
creer_patient("Martin", "Sophie", "female", "1990-03-22")


import requests
import json

BASE_URL = "http://127.0.0.1:8080"
headers = {"Content-Type": "application/json"}

# Récupération de l'ID du patient sauvegardé
with open("patient_id.txt", "r") as f:
    patient_id = f.read().strip()
print("patient id :", patient_id)

# Création de l'observation de fréquence cardiaque
observation = {
    "resourceType": "Observation",
    "status": "final",
    "category": [{
        "coding": [{
            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
            "code": "vital-signs"
        }]
    }],
    "code": {
        "coding": [{
            "system": "http://loinc.org",
            "code": "8867-4",
            "display": "Heart rate"
        }]
    },
    "subject": {"reference": "Patient/" + patient_id},
    "effectiveDateTime": "2025-01-15T10:30:00Z",
    "valueQuantity": {
        "value": 72,
        "unit": "beats/minute",
        "system": "http://unitsofmeasure.org",
        "code": "/min"
    }
}

# POST : création
reponse = requests.post(BASE_URL + "/Observation",
                        headers=headers, data=json.dumps(observation))
print("code reponse creation :", reponse.status_code)

if reponse.status_code == 201:
    obs_id = reponse.json()["id"]
    print("observation creee ! id :", obs_id)
    with open("observation_id.txt", "w") as f:
        f.write(obs_id)

    # PUT : mise à jour de la valeur 72 → 85 bpm
    observation["id"] = obs_id
    observation["status"] = "amended"
    observation["valueQuantity"]["value"] = 85

    reponse2 = requests.put(BASE_URL + "/Observation/" + obs_id,
                            headers=headers, data=json.dumps(observation))
    print("code reponse mise a jour :", reponse2.status_code)
    if reponse2.status_code == 200:
        print("observation mise a jour : 72 → 85 bpm")



import requests

BASE_URL = "http://127.0.0.1:8080"
headers = {"Content-Type": "application/json"}

# Récupération des IDs sauvegardés
with open("patient_id.txt", "r") as f:
    patient_id = f.read().strip()
with open("observation_id.txt", "r") as f:
    obs_id = f.read().strip()

# 1. Lecture du patient (GET)
print("---- LECTURE DU PATIENT ----")
reponse = requests.get(BASE_URL + "/Patient/" + patient_id,
                       headers=headers)
print("code reponse :", reponse.status_code)
if reponse.status_code == 200:
    data = reponse.json()
    print("patient trouve :",
          data["name"][0]["given"][0],
          data["name"][0]["family"])

# 2. Lecture de l'observation (GET)
print("\n---- LECTURE DE L'OBSERVATION ----")
reponse2 = requests.get(BASE_URL + "/Observation/" + obs_id,
                        headers=headers)
print("code reponse :", reponse2.status_code)
if reponse2.status_code == 200:
    valeur = reponse2.json()["valueQuantity"]["value"]
    print("frequence cardiaque :", valeur, "bpm")

# 3. Suppression de l'observation (DELETE)
print("\n---- SUPPRESSION DE L'OBSERVATION ----")
reponse3 = requests.delete(BASE_URL + "/Observation/" + obs_id,
                           headers=headers)
print("code reponse :", reponse3.status_code)
if reponse3.status_code == 200:
    print("observation supprimee !")

# 4. Vérification : le patient existe toujours ?
print("\n---- LE PATIENT EST-IL ENCORE LA ? ----")
reponse4 = requests.get(BASE_URL + "/Patient/" + patient_id,
                        headers=headers)
print("code reponse :", reponse4.status_code)
if reponse4.status_code == 200:
    print("oui ! le patient existe toujours")
    print("supprimer une observation ne supprime pas le patient")



import requests
import json

BASE_URL = "http://127.0.0.1:8080"
headers = {"Content-Type": "application/json"}

# Test 1 : erreur 400 — champ "status" manquant
print("---- TEST ERREUR 400 ----")
observation_incomplete = {
    "resourceType": "Observation"
    # status manquant volontairement
}
reponse = requests.post(BASE_URL + "/Observation",
                        headers=headers,
                        data=json.dumps(observation_incomplete))
print("code reponse :", reponse.status_code)
if reponse.status_code == 400:
    print("erreur 400 = champ status manquant, le serveur refuse !")

# Test 2 : erreur 404 — patient inexistant
print("\n---- TEST ERREUR 404 ----")
reponse2 = requests.get(BASE_URL + "/Patient/id_qui_nexiste_pas",
                        headers=headers)
print("code reponse :", reponse2.status_code)
if reponse2.status_code == 404:
    print("erreur 404 = patient introuvable !")

# Test 3 : erreur 404 — observation déjà supprimée
print("\n---- TEST OBSERVATION SUPPRIMEE ----")
with open("observation_id.txt", "r") as f:
    obs_id = f.read().strip()
reponse3 = requests.get(BASE_URL + "/Observation/" + obs_id,
                        headers=headers)
print("code reponse :", reponse3.status_code)
if reponse3.status_code == 404:
    print("erreur 404 = observation supprimee, introuvable !")==============—