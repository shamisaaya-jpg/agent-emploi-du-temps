"""
Fonctions du Membre 1 : consulter et créer des événements Google Calendar.

Ces fonctions seront appelées par l'agent IA (Membre 2, Function Calling)
et par l'interface (Membre 3). Elles :
  - reçoivent des paramètres simples (texte) : titre, date, heure, durée ;
  - retournent des dictionnaires simples (faciles à afficher / convertir en JSON) ;
  - lèvent ValueError avec un message clair si une donnée est invalide.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from auth import get_service

FUSEAU = "Africa/Casablanca"
CALENDAR_ID = "primary"  # agenda principal du compte connecté


def _lire_date(texte):
    try:
        return datetime.strptime(texte, "%Y-%m-%d")
    except (TypeError, ValueError):
        raise ValueError(f"Date invalide : '{texte}' (format attendu AAAA-MM-JJ, ex : 2026-12-20)")


def _lire_heure(texte):
    try:
        return datetime.strptime(texte, "%H:%M")
    except (TypeError, ValueError):
        raise ValueError(f"Heure invalide : '{texte}' (format attendu HH:MM, ex : 14:30)")


def _resume(ev):
    """Transforme un événement Google (gros dictionnaire) en dictionnaire simple."""
    debut = ev.get("start", {})
    fin = ev.get("end", {})
    return {
        "id": ev.get("id"),
        "titre": ev.get("summary", "(sans titre)"),
        "debut": debut.get("dateTime", debut.get("date")),  # "date" = journée entière
        "fin": fin.get("dateTime", fin.get("date")),
        "description": ev.get("description", ""),
        "lien": ev.get("htmlLink"),
    }


def list_events(date_debut=None, date_fin=None, max_results=10, service=None):
    """
    Consulter les événements de l'agenda.

    date_debut : "AAAA-MM-JJ" (par défaut : maintenant)
    date_fin   : "AAAA-MM-JJ" inclus (par défaut : pas de limite)
    max_results: nombre maximum d'événements retournés
    Retour     : liste de dictionnaires {id, titre, debut, fin, description, lien}
    """
    tz = ZoneInfo(FUSEAU)
    debut = _lire_date(date_debut).replace(tzinfo=tz) if date_debut else datetime.now(tz)

    params = {
        "calendarId": CALENDAR_ID,
        "timeMin": debut.isoformat(),
        "maxResults": int(max_results),
        "singleEvents": True,   # développe les événements répétitifs
        "orderBy": "startTime",
    }
    if date_fin:
        fin = _lire_date(date_fin).replace(tzinfo=tz) + timedelta(days=1)  # fin de journée incluse
        if fin <= debut:
            raise ValueError("La date de fin doit être après la date de début.")
        params["timeMax"] = fin.isoformat()

    service = service or get_service()
    reponse = service.events().list(**params).execute()
    return [_resume(ev) for ev in reponse.get("items", [])]


def create_event(titre, date, heure, duree_minutes=60, description="", service=None):
    """
    Créer un événement dans l'agenda.

    titre         : ex "Réunion projet IA"
    date          : "AAAA-MM-JJ"  ex "2026-12-20"
    heure         : "HH:MM"       ex "14:30"
    duree_minutes : ex 90 (par défaut 60)
    Retour        : dictionnaire {id, titre, debut, fin, description, lien}
    """
    if not titre or not str(titre).strip():
        raise ValueError("Le titre de l'événement est obligatoire.")
    try:
        duree = int(duree_minutes)
    except (TypeError, ValueError):
        raise ValueError(f"Durée invalide : '{duree_minutes}' (nombre de minutes attendu)")
    if duree <= 0:
        raise ValueError("La durée doit être supérieure à 0 minute.")

    d = _lire_date(date)
    h = _lire_heure(heure)
    debut = d.replace(hour=h.hour, minute=h.minute)
    fin = debut + timedelta(minutes=duree)

    corps = {
        "summary": str(titre).strip(),
        "description": description or "",
        "start": {"dateTime": debut.isoformat(), "timeZone": FUSEAU},
        "end": {"dateTime": fin.isoformat(), "timeZone": FUSEAU},
    }

    service = service or get_service()
    ev = service.events().insert(calendarId=CALENDAR_ID, body=corps).execute()
    return _resume(ev)
