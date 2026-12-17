# Membre 1 — Google Calendar API et authentification

**Projet :** Agent intelligent de gestion d'emploi du temps
**Livrable :** programme Python qui **consulte** et **crée** des événements dans Google Calendar.

---

## 1. Fichiers

| Fichier | Rôle |
|---|---|
| `auth.py` | Authentification OAuth 2.0 → `get_service()` |
| `calendar_api.py` | `list_events()` et `create_event()` |
| `main.py` | Programme livrable (menu dans le terminal) |
| `verifier_connexion.py` | Test **réel** de connexion à Google Calendar |
| `test_calendar_api.py` | Tests **automatiques** (sans Internet, service simulé) |
| `credentials.json` | ⚠️ À télécharger depuis Google Cloud (secret, pas sur GitHub) |
| `token.json` | Créé automatiquement après la 1re connexion (secret) |

---

## 2. Configuration Google Cloud Console (à faire 1 seule fois)

| Étape | Où | Action |
|---|---|---|
| 1 | console.cloud.google.com | **Nouveau projet** → nom : `agent-emploi-du-temps` |
| 2 | API et services → Bibliothèque | Chercher **Google Calendar API** → **Activer** |
| 3 | Google Auth Platform → Branding (écran de consentement) | Nom de l'application + e-mail → Enregistrer |
| 4 | Google Auth Platform → Audience | Type **Externe** ; ajouter votre e-mail dans **Utilisateurs test** |
| 5 | Google Auth Platform → Clients (Identifiants) | **Créer un client** → type **Application de bureau** |
| 6 | Même page | **Télécharger le JSON** → le renommer `credentials.json` → le mettre dans ce dossier |

> Les noms des menus peuvent légèrement changer selon la version de la console.

---

## 3. Installation et lancement

```bash
pip install -r requirements.txt
```

```bash
python verifier_connexion.py
```
→ 1re fois : le navigateur s'ouvre → se connecter → **Autoriser**. Le fichier `token.json` est créé.

```bash
python main.py
```

---

## 4. Comment marche OAuth 2.0 (simple)

| Étape | Ce qui se passe |
|---|---|
| 1 | Le programme lit `credentials.json` (identité de **l'application**) |
| 2 | Le navigateur s'ouvre : **l'utilisateur** se connecte et autorise l'accès à l'agenda |
| 3 | Google renvoie un **jeton d'accès** (+ jeton de rafraîchissement) |
| 4 | Le jeton est enregistré dans `token.json` |
| 5 | Ensuite : plus besoin du navigateur, le jeton est réutilisé / rafraîchi automatiquement |

- **Scope utilisé :** `https://www.googleapis.com/auth/calendar` = lecture + écriture.
- **Avantage :** le programme ne connaît **jamais** le mot de passe Google.

---

## 5. Les fonctions (pour le Membre 2 et le Membre 3)

### `list_events(date_debut=None, date_fin=None, max_results=10)`

| Paramètre | Format | Exemple | Par défaut |
|---|---|---|---|
| `date_debut` | `AAAA-MM-JJ` | `"2026-12-20"` | maintenant |
| `date_fin` | `AAAA-MM-JJ` (incluse) | `"2026-12-22"` | pas de limite |
| `max_results` | entier | `10` | 10 |

### `create_event(titre, date, heure, duree_minutes=60, description="")`

| Paramètre | Format | Exemple |
|---|---|---|
| `titre` | texte (obligatoire) | `"Réunion projet IA"` |
| `date` | `AAAA-MM-JJ` | `"2026-12-20"` |
| `heure` | `HH:MM` | `"14:30"` |
| `duree_minutes` | entier > 0 | `90` |
| `description` | texte | `"Salle B12"` |

### Valeur retournée (les deux fonctions)

```python
{"id": "abc123", "titre": "Réunion projet IA",
 "debut": "2026-12-20T14:30:00+01:00", "fin": "2026-12-20T16:00:00+01:00",
 "description": "", "lien": "https://calendar.google.com/..."}
```
- `list_events` → **liste** de ces dictionnaires.
- Donnée invalide → `ValueError` avec un message en français (à afficher par l'interface).

### Exemple

```python
from calendar_api import list_events, create_event

create_event("Réunion projet IA", "2026-12-20", "14:30", 90)
for ev in list_events("2026-12-20", "2026-12-20"):
    print(ev["debut"], ev["titre"])
```

---

## 6. Tests

| Test | Commande | Besoin d'Internet ? |
|---|---|---|
| Tests automatiques (12 tests) | `python -m pytest -v` | Non (service simulé) |
| Test réel de connexion | `python verifier_connexion.py` | Oui + `credentials.json` |
| Test manuel complet | `python main.py` → créer puis lister | Oui |

**Ce que vérifient les tests automatiques :**
- format des événements retournés (avec ou sans titre, journée entière) ;
- agenda vide ;
- calcul de la période (`date_fin` incluse) ;
- calcul de l'heure de fin (ex : 14:30 + 90 min = 16:00, passage de minuit) ;
- refus des données invalides (titre vide, date/heure impossible, durée ≤ 0 ou non numérique).

---

## 7. Problèmes fréquents

| Erreur | Solution |
|---|---|
| `credentials.json introuvable` | Refaire l'étape 6 de la section 2 |
| `access_denied` / « application non validée » | Ajouter votre e-mail dans **Utilisateurs test** (étape 4) |
| `Google Calendar API has not been used` | Activer l'API (étape 2) |
| `invalid_grant` / jeton expiré | Supprimer `token.json` puis relancer |
| `ZoneInfoNotFoundError` (Windows) | `pip install tzdata` |
