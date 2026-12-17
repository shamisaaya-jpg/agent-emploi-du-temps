"""
Test RÉEL de connexion à Google Calendar (nécessite credentials.json).
Lancer :  python verifier_connexion.py
"""
from auth import get_service
from calendar_api import list_events

print("1) Authentification OAuth 2.0 ...")
service = get_service()
print("   OK")

print("2) Accès à l'agenda principal ...")
agenda = service.calendars().get(calendarId="primary").execute()
print(f"   OK : agenda « {agenda['summary']} » (fuseau {agenda.get('timeZone')})")

print("3) Lecture des 5 prochains événements ...")
evenements = list_events(max_results=5, service=service)
if not evenements:
    print("   Aucun événement à venir.")
for ev in evenements:
    print(f"   - {ev['debut']} | {ev['titre']}")

print("\nConnexion à Google Calendar : RÉUSSIE")
