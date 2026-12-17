"""
Programme livrable du Membre 1 : consulter et créer des événements.
Lancer :  python main.py
"""
from auth import get_service
from calendar_api import create_event, list_events


def afficher(evenements):
    if not evenements:
        print("Aucun événement trouvé.")
        return
    for i, ev in enumerate(evenements, 1):
        print(f"{i}. {ev['debut']} -> {ev['fin']} | {ev['titre']}")


def menu():
    service = get_service()
    while True:
        print("\n===== Agenda Google =====")
        print("1. Voir les prochains événements")
        print("2. Voir les événements entre deux dates")
        print("3. Créer un événement")
        print("0. Quitter")
        choix = input("Votre choix : ").strip()
        try:
            if choix == "1":
                afficher(list_events(max_results=10, service=service))
            elif choix == "2":
                d1 = input("Date début (AAAA-MM-JJ) : ").strip()
                d2 = input("Date fin   (AAAA-MM-JJ) : ").strip()
                afficher(list_events(d1, d2, max_results=50, service=service))
            elif choix == "3":
                titre = input("Titre : ")
                date = input("Date (AAAA-MM-JJ) : ").strip()
                heure = input("Heure (HH:MM) : ").strip()
                duree = input("Durée en minutes [60] : ").strip() or "60"
                desc = input("Description (optionnel) : ")
                ev = create_event(titre, date, heure, duree, desc, service=service)
                print(f"Événement créé : {ev['titre']} le {ev['debut']}")
                print(f"Lien : {ev['lien']}")
            elif choix == "0":
                break
            else:
                print("Choix invalide.")
        except ValueError as e:
            print(f"Erreur : {e}")


if __name__ == "__main__":
    menu()
