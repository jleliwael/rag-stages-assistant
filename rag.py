import os
import json
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# ── Chargement des données ────────────────────────────────

def load_data():
    with open("data/stages.json", "r", encoding="utf-8") as f:
        return json.load(f)

# ── Formatage d'un étudiant ───────────────────────────────

def format_student(r):
    return (
        f"Étudiant: {r['prenom']} {r['nom']} | Filière: {r['filiere']} | "
        f"Inscription: {r['num_inscription']} | "
        f"Email: {r.get('email', 'N/A')} | Téléphone: {r.get('telephone', 'N/A')} | "
        f"Ville résidence: {r.get('ville_residence', 'N/A')} | "
        f"Organisme: {r['organisme']} | Ville stage: {r['adresse_organisme']} | "
        f"Secteur: {r['secteur']} | Tuteur: {r['tuteur_entreprise']} | "
        f"Encadrant: {r['encadrant_pedagogique']} | "
        f"Début: {r['date_debut']} | Fin: {r['date_fin']} | "
        f"Sujet: {r['sujet_stage']} | NDP: {r['NDP']}/25 | "
        f"NQR: {r['NQR']}/30 | NQS: {r['NQS']}/45 | "
        f"Note finale: {r['note_finale']}/20 | Décision: {r['decision']} | "
        f"Plagiat: {r['taux_plagiat']}% | Président jury: {r['president_jury']} | "
        f"Rapporteur: {r['rapporteur']}"
    )

# ── Filtres supplémentaires ───────────────────────────────

def apply_extra_filters(q, results):
    # Décision
    if 'non affecté' in q or 'non affectes' in q or 'non affectés' in q:
        results = [r for r in results if r['decision'].lower() == 'non affecté']
    elif 'non validé' in q or 'non valide' in q:
        results = [r for r in results if r['decision'].lower() == 'non validé']
    elif 'sous réserve' in q or 'sous reserve' in q:
        results = [r for r in results if r['decision'].lower() == 'validé sous réserve']
    elif 'validé' in q or 'valide' in q:
        results = [r for r in results if r['decision'].lower() == 'validé']

    # Note minimale
    for seuil in [19, 18, 17, 16, 15, 14, 13, 12, 10]:
        if (f"supérieure à {seuil}" in q or f"superieure a {seuil}" in q
                or f"> {seuil}" in q or f"plus de {seuil}" in q):
            results = [r for r in results if r['note_finale'] != '' and float(r['note_finale']) > seuil]
            break

    # Note maximale
    for seuil in [19, 18, 17, 16, 15, 14, 13, 12, 10]:
        if (f"inférieure à {seuil}" in q or f"inferieure a {seuil}" in q
                or f"< {seuil}" in q or f"moins de {seuil}" in q):
            results = [r for r in results if r['note_finale'] != '' and float(r['note_finale']) < seuil]
            break

    # Plagiat
    for seuil in [20, 18, 15, 12, 10, 8, 5]:
        if (f"plagiat supérieur à {seuil}" in q or f"plagiat superieur a {seuil}" in q
                or f"plagiat > {seuil}" in q):
            results = [r for r in results if r['taux_plagiat'] != '' and float(r['taux_plagiat']) > seuil]
            break

    # Ville résidence
    for ville in ["sousse", "tunis", "sfax", "monastir", "mahdia", "nabeul", "bizerte", "kairouan", "gabes", "ariana"]:
        if ville in q:
            results = [r for r in results if r.get('ville_residence', '').lower() == ville]
            break

    return results if results else None

# ── Filtrage exact sur toute la base ─────────────────────

def filter_exact(question, data):
    q = question.lower()

    # Recherche par nom + prénom étudiant
    for r in data:
        nom = r['nom'].lower()
        prenom = r['prenom'].lower()
        if nom in q and prenom in q:
            return [r]
        if nom in q:
            candidates = [x for x in data if x['nom'].lower() == nom]
            if len(candidates) == 1:
                return candidates

    # Encadrant
    encadrants = sorted(set(r['encadrant_pedagogique'].lower() for r in data if r['encadrant_pedagogique']))
    for enc in encadrants:
        if enc in q:
            results = [r for r in data if r['encadrant_pedagogique'].lower() == enc]
            return apply_extra_filters(q, results) or results

    # Organisme
    organismes = sorted(set(r['organisme'].lower() for r in data if r['organisme']))
    for org in organismes:
        if org in q:
            results = [r for r in data if r['organisme'].lower() == org]
            return apply_extra_filters(q, results) or results

    # Filière
    filieres = sorted(set(r['filiere'].lower() for r in data if r['filiere']))
    for fil in filieres:
        if fil in q:
            results = [r for r in data if r['filiere'].lower() == fil]
            return apply_extra_filters(q, results) or results

    # Secteur
    secteurs = sorted(set(r['secteur'].lower() for r in data if r['secteur']))
    for sec in secteurs:
        if sec in q:
            results = [r for r in data if r['secteur'].lower() == sec]
            return apply_extra_filters(q, results) or results

    # Tuteur
    tuteurs = sorted(set(r['tuteur_entreprise'].lower() for r in data if r['tuteur_entreprise']))
    for tut in tuteurs:
        if tut in q:
            results = [r for r in data if r['tuteur_entreprise'].lower() == tut]
            return apply_extra_filters(q, results) or results

    # Président jury
    presidents = sorted(set(r['president_jury'].lower() for r in data if r['president_jury']))
    for pres in presidents:
        if pres in q:
            results = [r for r in data if r['president_jury'].lower() == pres]
            return apply_extra_filters(q, results) or results

    # Décision seule
    result = apply_extra_filters(q, data)
    return result if result != data else None

# ── Recherche par mots-clés ───────────────────────────────

def search_relevant(question, data, max_results=50):
    question_lower = question.lower()
    keywords = [kw for kw in question_lower.split() if len(kw) > 2]
    scored = []
    for r in data:
        text = " ".join(str(v) for v in r.values()).lower()
        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            scored.append((score, r))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return data[:max_results]
    return [r for _, r in scored[:max_results]]

# ── Détection du type de question ────────────────────────

def is_list_question(question):
    keywords = [
        "liste des encadrants", "liste des sujets", "liste des organismes",
        "liste des tuteurs", "liste des filières", "liste des secteurs",
        "liste des entreprises", "tous les encadrants", "tous les sujets",
        "toutes les filières", "tous les organismes", "tous les tuteurs",
        "donne moi les encadrants", "donne moi les sujets"
    ]
    return any(kw in question.lower() for kw in keywords)

def is_global_stats_question(question):
    global_keywords = [
        "répartition globale", "par filière", "par secteur", "par organisme",
        "statistiques générales", "bilan général", "vue d'ensemble", "distribution"
    ]
    specific_keywords = [
        "encadrant", "tuteur", "organisme", "filière", "secteur",
        "étudiant", "qui", "quel", "combien", "nombre"
    ]
    q = question.lower()
    has_global = any(kw in q for kw in global_keywords)
    has_specific = any(kw in q for kw in specific_keywords)
    return has_global and not has_specific

def is_count_question(question):
    keywords = ["combien", "nombre de", "nombre d'", "quel est le nombre", "total de"]
    return any(kw in question.lower() for kw in keywords)

def is_ranking_question(question):
    keywords = [
        "meilleure note", "meilleures notes", "plus haute note", "top",
        "meilleur étudiant", "pire note", "plus faible note", "classement",
        "classer", "trier", "ordre", "premier", "dernier",
        "plus haut plagiat", "plagiat le plus élevé"
    ]
    return any(kw in question.lower() for kw in keywords)

def is_average_question(question):
    keywords = ["moyenne", "note moyenne", "moyenne des notes"]
    return any(kw in question.lower() for kw in keywords)

# ── Handlers spécialisés ─────────────────────────────────

def handle_list_question(question, data):
    q = question.lower()
    if "encadrant" in q:
        items = sorted(set(r['encadrant_pedagogique'] for r in data if r['encadrant_pedagogique']))
        label = f"encadrants pédagogiques ({len(items)} au total)"
    elif "sujet" in q:
        items = sorted(set(r['sujet_stage'] for r in data if r['sujet_stage']))
        label = f"sujets de stage ({len(items)} au total)"
    elif "organisme" in q or "entreprise" in q:
        items = sorted(set(r['organisme'] for r in data if r['organisme']))
        label = f"organismes d'accueil ({len(items)} au total)"
    elif "tuteur" in q:
        items = sorted(set(r['tuteur_entreprise'] for r in data if r['tuteur_entreprise']))
        label = f"tuteurs entreprise ({len(items)} au total)"
    elif "filière" in q:
        items = sorted(set(r['filiere'] for r in data if r['filiere']))
        label = f"filières ({len(items)} au total)"
    elif "secteur" in q:
        items = sorted(set(r['secteur'] for r in data if r['secteur']))
        label = f"secteurs ({len(items)} au total)"
    else:
        return None
    liste = "\n".join(f"{i+1}. {item}" for i, item in enumerate(items))
    return f"Liste complète des {label} :\n{liste}"

def handle_global_stats(data):
    total = len(data)
    valides = sum(1 for r in data if r['decision'] == 'Validé')
    sous_reserve = sum(1 for r in data if r['decision'] == 'Validé sous réserve')
    non_valides = sum(1 for r in data if r['decision'] == 'Non validé')
    non_affectes = sum(1 for r in data if r['decision'] == 'Non affecté')

    context = f"""Statistiques complètes ({total} étudiants) :
- Total : {total}
- Validés : {valides} ({round(valides/total*100)}%)
- Validés sous réserve : {sous_reserve} ({round(sous_reserve/total*100)}%)
- Non validés : {non_valides} ({round(non_valides/total*100)}%)
- Non affectés : {non_affectes} ({round(non_affectes/total*100)}%)

Répartition par filière :\n"""

    filieres = {}
    for r in data:
        filieres[r['filiere']] = filieres.get(r['filiere'], 0) + 1
    for f, count in sorted(filieres.items(), key=lambda x: -x[1]):
        context += f"- {f} : {count} étudiants\n"

    secteurs = {}
    for r in data:
        secteurs[r['secteur']] = secteurs.get(r['secteur'], 0) + 1
    context += "\nRépartition par secteur :\n"
    for s, count in sorted(secteurs.items(), key=lambda x: -x[1]):
        context += f"- {s} : {count} étudiants\n"

    organismes = {}
    for r in data:
        organismes[r['organisme']] = organismes.get(r['organisme'], 0) + 1
    context += "\nTop organismes d'accueil :\n"
    for o, count in sorted(organismes.items(), key=lambda x: -x[1])[:10]:
        context += f"- {o} : {count} étudiants\n"

    encadrants = {}
    for r in data:
        encadrants[r['encadrant_pedagogique']] = encadrants.get(r['encadrant_pedagogique'], 0) + 1
    context += "\nCharge par encadrant :\n"
    for e, count in sorted(encadrants.items(), key=lambda x: -x[1]):
        context += f"- {e} : {count} étudiants\n"

    return context, total

def handle_count_question(question, data):
    exact = filter_exact(question, data)
    if exact is not None:
        count = len(exact)
        count_info = f"Nombre EXACT dans la base complète ({len(data)} étudiants) : {count} étudiants correspondent.\n\n"
        context = count_info + "\n\n".join([format_student(r) for r in exact[:20]])
        return context, count
    else:
        relevant = search_relevant(question, data, max_results=200)
        count = len(relevant)
        count_info = f"Nombre trouvé ({len(data)} étudiants) : {count} étudiants correspondent.\n\n"
        context = count_info + "\n\n".join([format_student(r) for r in relevant[:20]])
        return context, count

def handle_ranking_question(question, data):
    q = question.lower()
    exact = filter_exact(question, data)
    pool = exact if exact else data
    pool = [r for r in pool if r['note_finale'] != '']

    if "plagiat" in q:
        reverse = "élevé" in q or "haut" in q or "plus" in q
        sorted_data = sorted(
            [r for r in pool if r['taux_plagiat'] != ''],
            key=lambda x: float(x['taux_plagiat']),
            reverse=reverse
        )
    elif "faible" in q or "pire" in q or "dernier" in q or "bas" in q:
        sorted_data = sorted(pool, key=lambda x: float(x['note_finale']))
    else:
        sorted_data = sorted(pool, key=lambda x: float(x['note_finale']), reverse=True)

    context = f"Classement ({len(sorted_data)} étudiants) :\n\n"
    context += "\n\n".join([format_student(r) for r in sorted_data[:20]])
    return context, len(sorted_data)

def handle_average_question(question, data):
    exact = filter_exact(question, data)
    pool = exact if exact else data
    notes = [float(r['note_finale']) for r in pool if r['note_finale'] != '']
    if notes:
        moyenne = round(sum(notes) / len(notes), 2)
        context = f"Calcul sur {len(pool)} étudiants filtrés :\n"
        context += f"- Nombre de notes disponibles : {len(notes)}\n"
        context += f"- Note moyenne : {moyenne}/20\n"
        context += f"- Note max : {max(notes)}/20\n"
        context += f"- Note min : {min(notes)}/20\n\n"
        context += "\n\n".join([format_student(r) for r in pool[:20]])
        return context, len(pool)
    return "Aucune note disponible pour ce filtre.", 0

# ── Fonction principale ───────────────────────────────────

def get_rag_response(question):
    data = load_data()
    context = ""
    relevant_count = 0

    # 1. Liste complète
    if is_list_question(question):
        result = handle_list_question(question, data)
        if result:
            context = result
            relevant_count = len(data)

    # 2. Stats globales
    elif is_global_stats_question(question):
        context, relevant_count = handle_global_stats(data)

    # 3. Moyenne
    elif is_average_question(question):
        context, relevant_count = handle_average_question(question, data)

    # 4. Classement
    elif is_ranking_question(question):
        context, relevant_count = handle_ranking_question(question, data)

    # 5. Comptage avec filtre
    elif is_count_question(question):
        context, relevant_count = handle_count_question(question, data)

    # 6. Question générale avec filtre exact
    else:
        exact = filter_exact(question, data)
        if exact is not None:
            context = "\n\n".join([format_student(r) for r in exact[:20]])
            relevant_count = len(exact)
        else:
            relevant = search_relevant(question, data, max_results=50)
            context = "\n\n".join([format_student(r) for r in relevant[:20]])
            relevant_count = len(relevant)

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )

    prompt = f"""Tu es un assistant intelligent pour la Direction des Stages de l'ENISo.

RÈGLES STRICTES :
1. Réponds UNIQUEMENT avec les données fournies ci-dessous.
2. Si une information n'est PAS dans les données, dis : "Cette information n'est pas disponible dans la base de données."
3. N'invente JAMAIS de données.
4. Si les données sont insuffisantes, dis-le explicitement.
5. Ne complète jamais avec ta mémoire générale.

Champs disponibles : nom, prénom, filière, num_inscription, email, telephone, ville_residence, organisme, adresse_organisme, secteur, tuteur_entreprise, encadrant_pedagogique, date_debut, date_fin, sujet_stage, NDP(/25), NQR(/30), NQS(/45), note_finale(/20), decision, taux_plagiat, president_jury, rapporteur.

Base complète : {len(data)} étudiants.
Données ({relevant_count} entrées trouvées) :
{context}

Question : {question}

Réponse :"""

    response = llm.invoke(prompt)
    return response.content