"""
chatbot.py — Chatbot IA avec Google Gemini (nouveau SDK google-genai)
"""
import os
from database import get_catalogue_chatbot, get_stats

_historique = []

SYSTEM_PROMPT = """Tu es BookMind AI, l'assistant intelligent de la bibliotheque BookMind.
Tu reponds TOUJOURS en francais, de facon claire, utile et amicale.

Regles :
- Utilise UNIQUEMENT les donnees du catalogue fourni.
- Ne jamais inventer de livres absents du catalogue.
- Pour la disponibilite, Dispo:X/Y signifie X exemplaires disponibles sur Y total.
- Fais des recommandations intelligentes basees sur les categories.
- Utilise des emojis pour rendre tes reponses agreables.
- Ton nom est BookMind AI.

Catalogue :
{catalogue}

Statistiques : {stats}
"""

def _get_system():
    s = get_stats()
    stats = f"Livres:{s['total_livres']} | Utilisateurs:{s['total_users']} | Emprunts actifs:{s['emprunts_actifs']}"
    return SYSTEM_PROMPT.format(catalogue=get_catalogue_chatbot(), stats=stats)

def envoyer_message(message: str) -> str:
    global _historique
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return (
            "Cle API Gemini manquante.\n\n"
            "1. Va sur https://aistudio.google.com/app/apikey\n"
            "2. Cree une cle gratuite\n"
            "3. Dans le terminal : set GEMINI_API_KEY=ta-cle\n"
            "4. Relance app.py"
        )
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)

        # Construire l'historique au format attendu
        contents = []
        for msg in _historique:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))

        # Ajouter le message actuel
        contents.append(types.Content(role="user", parts=[types.Part(text=message)]))

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=_get_system(),
                max_output_tokens=1024,
                temperature=0.7,
            )
        )

        reponse = response.text
        _historique.append({"role": "user",      "content": message})
        _historique.append({"role": "assistant", "content": reponse})
        return reponse

    except Exception as e:
        err = str(e)
        if "API_KEY" in err or "invalid" in err.lower() or "key" in err.lower():
            return "Cle API invalide. Verifie ta cle sur https://aistudio.google.com/app/apikey"
        if "404" in err:
            return "Modele introuvable. Verifie que ta cle est valide."
        return f"Erreur Gemini : {err}"

def reinitialiser():
    global _historique
    _historique = []
