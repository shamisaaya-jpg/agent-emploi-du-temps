"""
Tests de fonctionnement SANS connexion Internet :
on remplace le service Google par un faux service (MagicMock).
Lancer :  python -m pytest -v
"""
from unittest.mock import MagicMock

import pytest

from calendar_api import create_event, list_events


def faux_service(items=None):
    service = MagicMock()
    service.events().list().execute.return_value = {"items": items or []}
    service.events().insert().execute.side_effect = lambda: {
        "id": "abc123",
        "summary": service.events().insert.call_args.kwargs["body"]["summary"],
        "start": service.events().insert.call_args.kwargs["body"]["start"],
        "end": service.events().insert.call_args.kwargs["body"]["end"],
        "htmlLink": "https://calendar.google.com/event?eid=abc123",
    }
    return service


# ---------- list_events ----------

def test_list_events_retourne_dictionnaires_simples():
    service = faux_service([
        {"id": "1", "summary": "Cours IA",
         "start": {"dateTime": "2026-12-20T10:00:00+01:00"},
         "end": {"dateTime": "2026-12-20T12:00:00+01:00"}},
        {"id": "2", "start": {"date": "2026-12-21"}, "end": {"date": "2026-12-22"}},
    ])
    evs = list_events(service=service)
    assert evs[0]["titre"] == "Cours IA"
    assert evs[0]["debut"] == "2026-12-20T10:00:00+01:00"
    assert evs[1]["titre"] == "(sans titre)"
    assert evs[1]["debut"] == "2026-12-21"   # événement sur toute la journée


def test_list_events_agenda_vide():
    assert list_events(service=faux_service([])) == []


def test_list_events_entre_deux_dates():
    service = faux_service([])
    list_events("2026-12-20", "2026-12-22", max_results=5, service=service)
    params = service.events().list.call_args.kwargs
    assert params["timeMin"].startswith("2026-12-20T00:00:00")
    assert params["timeMax"].startswith("2026-12-23T00:00:00")  # 22 inclus
    assert params["maxResults"] == 5
    assert params["orderBy"] == "startTime"


def test_list_events_dates_invalides():
    with pytest.raises(ValueError):
        list_events("20/12/2026", service=faux_service())
    with pytest.raises(ValueError):
        list_events("2026-12-22", "2026-12-20", service=faux_service())


# ---------- create_event ----------

def test_create_event_calcule_debut_et_fin():
    service = faux_service()
    ev = create_event("Réunion projet", "2026-12-20", "14:30", 90, service=service)
    corps = service.events().insert.call_args.kwargs["body"]
    assert corps["summary"] == "Réunion projet"
    assert corps["start"]["dateTime"] == "2026-12-20T14:30:00"
    assert corps["end"]["dateTime"] == "2026-12-20T16:00:00"
    assert corps["start"]["timeZone"] == "Africa/Casablanca"
    assert ev["id"] == "abc123"
    assert ev["lien"].startswith("https://")


def test_create_event_passe_minuit():
    service = faux_service()
    create_event("Soirée", "2026-12-31", "23:00", 120, service=service)
    corps = service.events().insert.call_args.kwargs["body"]
    assert corps["end"]["dateTime"] == "2027-01-01T01:00:00"


def test_create_event_duree_en_texte_acceptee():
    service = faux_service()
    create_event("Test", "2026-12-20", "09:00", "45", service=service)
    corps = service.events().insert.call_args.kwargs["body"]
    assert corps["end"]["dateTime"] == "2026-12-20T09:45:00"


@pytest.mark.parametrize("titre, date, heure, duree", [
    ("", "2026-12-20", "10:00", 60),          # titre vide
    ("A", "2026-13-40", "10:00", 60),         # date impossible
    ("A", "2026-12-20", "25:00", 60),         # heure impossible
    ("A", "2026-12-20", "10:00", 0),          # durée nulle
    ("A", "2026-12-20", "10:00", "une heure"),  # durée non numérique
])
def test_create_event_donnees_invalides(titre, date, heure, duree):
    service = faux_service()
    with pytest.raises(ValueError):
        create_event(titre, date, heure, duree, service=service)
    service.events().insert().execute.assert_not_called()
