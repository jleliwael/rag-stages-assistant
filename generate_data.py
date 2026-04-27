import pandas as pd
import random

prenoms_m = ["Mohamed", "Ahmed", "Ali", "Yassine", "Omar", "Khalil", "Amine", "Sami", "Nizar", "Farouk", "Bilel", "Hatem", "Wael", "Maher", "Zied"]
prenoms_f = ["Sana", "Ines", "Rania", "Mariem", "Yasmine", "Amira", "Leila", "Nour", "Rim", "Salma", "Donia", "Hana", "Sara", "Fatma", "Aya"]
noms = ["Ben Salem", "Trabelsi", "Karray", "Mzoughi", "Hamdi", "Jebali", "Sfar", "Bouaziz", "Gharbi", "Aouini", "Mansouri", "Rekik", "Chaabane", "Belhaj", "Dridi", "Amri", "Jlassi", "Belhadj", "Boughanmi", "Herelli", "Touil", "Karoui", "Zghal", "Fakhfakh", "Elloumi", "Mathlouthi", "Oueslati", "Zouari", "Cherni", "Saidi", "Haddad", "Bensalem", "Ayari", "Nasri", "Tlili"]

villes = ["Sousse", "Tunis", "Sfax", "Monastir", "Mahdia", "Nabeul", "Bizerte", "Kairouan", "Gabes", "Ariana"]

filieres = [
    "Informatique-Appliquée",
    "Génie-Télécom-Embarquées",
    "Électronique-Industrielle",
    "Mécatronique",
    "Génie-Mécanique-Productique"
]

entreprises = [
    ("Telnet Holding", "Tunis", "Informatique"),
    ("Orange Tunisie", "Tunis", "Télécom"),
    ("Tunisie Telecom", "Tunis", "Télécom"),
    ("Ooredoo Tunisie", "Tunis", "Télécom"),
    ("STB Bank", "Tunis", "Finance"),
    ("BIAT", "Tunis", "Finance"),
    ("Attijari Bank", "Tunis", "Finance"),
    ("Vermeg", "Tunis", "Informatique"),
    ("Sofrecom", "Tunis", "Télécom"),
    ("STEG", "Tunis", "Énergie"),
    ("SONEDE", "Tunis", "Énergie"),
    ("TUNISAIR", "Tunis", "Aéronautique"),
    ("SOPAL", "Sousse", "Industrie"),
    ("Leoni", "Sousse", "Industrie"),
    ("Yazaki", "Sousse", "Industrie"),
    ("Coficab", "Sousse", "Industrie"),
    ("GFI Tunisie", "Tunis", "Informatique"),
    ("Linedata", "Tunis", "Finance"),
    ("Wevioo", "Tunis", "Informatique"),
    ("IRSIT", "Tunis", "Recherche"),
    ("CERT", "Tunis", "Sécurité"),
    ("Proxym", "Tunis", "Informatique"),
    ("Talan Tunisie", "Tunis", "Informatique"),
    ("Capgemini Tunisie", "Tunis", "Informatique"),
    ("Accenture Tunisie", "Tunis", "Informatique"),
    ("IBM Tunisie", "Tunis", "Informatique"),
    ("Dell Tunisie", "Tunis", "Informatique"),
    ("Huawei Tunisie", "Tunis", "Télécom"),
]

sujets_ia = [
    "Développement d'un chatbot intelligent pour le service client",
    "Détection de fraude bancaire par deep learning",
    "Système de recommandation basé sur le filtrage collaboratif",
    "Analyse de sentiment des réseaux sociaux en arabe",
    "Classification automatique de documents par NLP",
    "Système de vision artificielle pour le contrôle qualité",
    "Prédiction de la consommation énergétique par ML",
    "Détection d'anomalies réseau par apprentissage automatique",
]

sujets_telecom = [
    "Optimisation des performances réseau 5G",
    "Déploiement et gestion de réseaux IoT industriels",
    "Analyse et optimisation du trafic réseau avec ML",
    "Conception d'un système de communication embarqué",
    "Sécurisation des communications dans les réseaux sans fil",
    "Implémentation d'un protocole de routage pour réseaux ad hoc",
    "Monitoring et supervision réseau avec dashboard temps réel",
]

sujets_info = [
    "Migration vers architecture microservices cloud-native",
    "Développement d'une application mobile RH basée sur Flutter",
    "Mise en place d'une plateforme DevOps CI/CD",
    "Développement d'un ERP modulaire pour PME",
    "Conception d'une API REST sécurisée pour système bancaire",
    "Automatisation des tests logiciels avec IA",
    "Blockchain pour la traçabilité des documents administratifs",
]

sujets_elec = [
    "Système de supervision énergétique intelligent",
    "Conception d'un onduleur solaire connecté",
    "Automatisation d'une ligne de production avec vision artificielle",
    "Système embarqué de surveillance de santé des machines",
    "Conception d'un variateur de vitesse pour moteur asynchrone",
]

sujets_mec = [
    "Optimisation de la maintenance prédictive des équipements",
    "Conception et simulation d'un bras robotique 6 axes",
    "Analyse par éléments finis d'une structure mécanique",
    "Optimisation topologique d'une pièce aéronautique",
    "Conception d'un système de convoyage automatisé",
]

encadrants = [
    "Dr. Sami Touil", "Dr. Rania Jlassi", "Dr. Leila Amri",
    "Dr. Hedi Karray", "Dr. Nabil Dridi", "Dr. Faouzi Rekik",
    "Dr. Amira Chaabane", "Dr. Zied Gharbi", "Dr. Imen Trabelsi",
    "Dr. Karim Mansouri"
]

jury_membres = [
    "Dr. Sami Touil", "Dr. Rania Jlassi", "Dr. Leila Amri",
    "Dr. Hedi Karray", "Dr. Nabil Dridi", "Dr. Faouzi Rekik",
    "Pr. Ahmed Belhaj", "Pr. Mohamed Zouari", "Pr. Fatma Elloumi"
]

decisions_weights = ["Validé", "Validé", "Validé", "Validé", "Validé sous réserve", "Non validé", "Non affecté"]

def get_sujet(filiere):
    if "Télécom" in filiere:
        return random.choice(sujets_telecom)
    elif "Informatique" in filiere:
        return random.choice(sujets_info + sujets_ia)
    elif "Électronique" in filiere:
        return random.choice(sujets_elec)
    else:
        return random.choice(sujets_mec)

def get_notes(decision):
    if decision == "Validé":
        ndp = random.randint(16, 25)
        nqr = random.randint(20, 30)
        nqs = random.randint(30, 45)
    elif decision == "Validé sous réserve":
        ndp = random.randint(12, 17)
        nqr = random.randint(15, 21)
        nqs = random.randint(22, 32)
    elif decision == "Non validé":
        ndp = random.randint(8, 13)
        nqr = random.randint(10, 16)
        nqs = random.randint(15, 25)
    else:
        return "", "", "", ""
    note_finale = round((ndp + nqr + nqs) / 5, 2)
    return ndp, nqr, nqs, note_finale

def generate_email(prenom, nom):
    p = prenom.lower().replace(" ", "").replace("é","e").replace("è","e").replace("ê","e").replace("à","a")
    n = nom.lower().replace(" ", "").replace("é","e").replace("è","e").replace("ê","e").replace("à","a")
    return f"{p}.{n}@eniso.u-sousse.tn"

def generate_phone():
    prefix = random.choice(["20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "50", "51", "52", "53", "54", "55", "56", "57", "58", "90", "91", "92", "93", "94", "95", "96", "97", "98", "99"])
    return f"+216 {prefix} {random.randint(100,999)} {random.randint(100,999)}"

random.seed(42)
records = []

for i in range(200):
    genre = random.choice(["M", "F"])
    prenom = random.choice(prenoms_m if genre == "M" else prenoms_f)
    nom = random.choice(noms)
    filiere = random.choice(filieres)
    code_filiere = filiere[:2].upper()
    num_inscription = f"2021-{code_filiere}-{str(i+1).zfill(3)}"

    entreprise, ville_org, secteur = random.choice(entreprises)
    sujet = get_sujet(filiere)
    tuteur = f"{random.choice(['M.', 'Mme'])} {random.choice(noms)}"
    encadrant = random.choice(encadrants)

    decision = random.choices(
        decisions_weights,
        weights=[50, 50, 50, 50, 20, 10, 15]
    )[0]

    ndp, nqr, nqs, note = get_notes(decision)

    if decision != "Non affecté":
        date_debut = f"{random.randint(1,10):02d}/02/2026"
        date_fin = "30/05/2026"
        plagiat = random.randint(2, 20)
        president = random.choice([j for j in jury_membres if j != encadrant])
        rapporteur = random.choice([j for j in jury_membres if j != encadrant and j != president])
    else:
        date_debut = date_fin = plagiat = president = rapporteur = ""

    records.append({
        "nom": nom,
        "prenom": prenom,
        "filiere": filiere,
        "num_inscription": num_inscription,
        "email": generate_email(prenom, nom),
        "telephone": generate_phone(),
        "ville_residence": random.choice(villes),
        "organisme": entreprise,
        "adresse_organisme": ville_org,
        "secteur": secteur,
        "tuteur_entreprise": tuteur,
        "encadrant_pedagogique": encadrant,
        "date_debut": date_debut,
        "date_fin": date_fin,
        "sujet_stage": sujet,
        "NDP": ndp,
        "NQR": nqr,
        "NQS": nqs,
        "note_finale": note,
        "decision": decision,
        "taux_plagiat": plagiat,
        "president_jury": president,
        "rapporteur": rapporteur
    })

df = pd.DataFrame(records)
df.to_csv("data/stages.csv", index=False)
print(f"✅ {len(df)} étudiants générés avec email, téléphone et ville !")
print(df['decision'].value_counts())