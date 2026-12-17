"""
Authentification OAuth 2.0 avec Google Calendar.

- 1re exécution : le navigateur s'ouvre, on se connecte au compte Google
  et on accepte l'accès. Le jeton est alors enregistré dans token.json.
- Exécutions suivantes : token.json est réutilisé (et rafraîchi si expiré).
"""
import os

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Droit demandé : lire ET écrire dans l'agenda
SCOPES = ["https://www.googleapis.com/auth/calendar"]

DOSSIER = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_FILE = os.path.join(DOSSIER, "credentials.json")  # téléchargé depuis Google Cloud
TOKEN_FILE = os.path.join(DOSSIER, "token.json")              # créé automatiquement


def _nouvelle_autorisation():
    """Ouvre le navigateur pour que l'utilisateur autorise l'application."""
    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(
            "Fichier credentials.json introuvable. Téléchargez-le depuis "
            "Google Cloud Console (Identifiants OAuth > Application de bureau) "
            f"et placez-le ici : {CREDENTIALS_FILE}"
        )
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    return flow.run_local_server(port=0)


def get_credentials():
    """Retourne des identifiants valides (token.json ou nouvelle autorisation)."""
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())          # jeton expiré -> on le rafraîchit
            except RefreshError:
                creds = _nouvelle_autorisation()  # jeton révoqué -> on recommence
        else:
            creds = _nouvelle_autorisation()

        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(creds.to_json())

    return creds


def get_service():
    """Retourne l'objet 'service' pour appeler Google Calendar API v3."""
    return build("calendar", "v3", credentials=get_credentials())
