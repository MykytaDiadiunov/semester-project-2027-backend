# Gra — `/game/`

Wszystkie zapytania wymagają tokena: `Authorization: Player <session_token>`. Obiekty **Round**, **CardDraw**, **Vote**, **GameResults** są opisane w [models.md](models.md). Kolejność kroków jest w [game-flow.md](game-flow.md).

---

## Rozpocząć grę

`POST /game/start/` — tylko **host**

Rozdaje role, saldo startowe i karty kandydatom. Status pokoju zmienia się na `in_game`.

Warunki: gra jest jeszcze w lobby, w pokoju jest co najmniej 5 graczy, wszyscy kliknęli „gotowy”.

**Ciało zapytania:** brak.

**Odpowiedź `201`:** bez ciała. Nowe dane przychodzą przez socket w `game_started` (pokój z rolami) albo przez `GET /room/me/`.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `403` | `{"detail": "You do not have permission to perform this action."}` | Nie jesteś hostem |
| `400` | `["Game already started or finished"]` | Gra już trwa albo się skończyła |
| `400` | `["Not all players are ready"]` | Nie wszyscy są gotowi |
| `400` | `["Need at least 5 players"]` | Mniej niż 5 graczy |
| `400` | `["Not enough cards in the deck"]` | W bazie jest za mało kart (nie powinno się zdarzyć) |

---

## Bieżąca runda

`GET /game/round/current/`

Ostatnia rozpoczęta runda w pokoju. Potrzebna, żeby pokazać timer po odświeżeniu strony. W trakcie gry aktualizacje przychodzą przez socket w `round_started`.

**Odpowiedź `200`:** **Round**

Przemówienie:

```json
{
  "id": "d2891086-cea0-49ac-91a5-5a4d01df2764",
  "number": 1,
  "kind": "speech",
  "duration_sec": 30,
  "started_at": "2026-12-12T00:54:06.964008Z",
  "ends_at": "2026-12-12T00:54:36.964008Z",
  "is_over": false,
  "seconds_left": 29,
  "room": { "id": "b92261ff-...", "name": "Belweder", "code": "8F5SB", "max_players": 8, "status": "in_game" },
  "candidate": {
    "id": "517ebed3-4f09-49fb-9738-eb8199692293",
    "nickname": "Celina",
    "avatar": "A_04",
    "is_ready": true,
    "balance": 1500000,
    "role": { "id": 1, "name": "Kandydat", "slug": "kandydat", "description": "...", "action_text": "Wygłoś przemówienie programowe", "start_balance": 1500000 },
    "is_host": false
  },
  "vote_progress": null
}
```

Głosowanie:

```json
{
  "id": "6ebe3980-00f7-4611-82d8-a2eeec63797e",
  "number": 3,
  "kind": "voting",
  "duration_sec": 120,
  "started_at": "2026-12-12T00:55:09.232464Z",
  "ends_at": "2026-12-12T00:57:09.232464Z",
  "is_over": false,
  "seconds_left": 119,
  "room": { "id": "b92261ff-...", "name": "Belweder", "code": "8F5SB", "max_players": 8, "status": "in_game" },
  "candidate": null,
  "vote_progress": { "voted": 0, "total": 3 }
}
```

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `404` | `{"detail": "Round not found"}` | Nie było jeszcze rund (trwa wybór kart). To normalne, nie pokazuj tego jako błędu |

---

## Następna runda / głosowanie / koniec gry

`POST /game/round/start/` — tylko **host**

Jeden przycisk dla hosta na całą grę. To, co robi, zależy od bieżącego stanu:

| Teraz | Co się stanie | Odpowiedź |
| --- | --- | --- |
| Nie było jeszcze rund | Pierwsze przemówienie | `201` + **Round** |
| Przemówienie, nie wszyscy już przemawiali | Następne przemówienie (losowy kandydat) | `201` + **Round** |
| Przemówił ostatni kandydat | Głosowanie | `201` + **Round** (`kind: "voting"`) |
| Głosowanie | Koniec gry, status `finished` | `201` **bez ciała** |

Nowa runda przychodzi do wszystkich przez socket w `round_started`, koniec gry — w `game_finished`.

**Ciało zapytania:** brak.

**Odpowiedź `201`:** **Round** (jak w `GET /game/round/current/`) albo puste ciało, jeśli gra się skończyła.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `403` | `{"detail": "You do not have permission to perform this action."}` | Nie jesteś hostem |
| `400` | `["The game is not in progress"]` | Gra nie trwa (lobby albo już się skończyła) |
| `400` | `["Not all candidates have picked a card"]` | Pierwsza runda, ale nie wszyscy kandydaci wybrali kartę |
| `400` | `["Current round is not over yet"]` | Timer bieżącej rundy jeszcze leci. Wyjątek: głosowanie można zakończyć wcześniej, jeśli wszyscy zagłosowali |

---

## Moje karty

`GET /game/card/me/`

3 karty, które kandydat dostał przy starcie gry. U pozostałych graczy — pusta tablica.

**Odpowiedź `200`:** tablica **CardDraw**

```json
[
  {
    "id": "0cd3242e-24ed-4724-a871-2926112c74bf",
    "is_picked": false,
    "slot_idx": 0,
    "card": {
      "id": 29,
      "name": "Smok w każdym mieście",
      "description": "Kraków ma Smoka Wawelskiego, więc każde miasto dostanie własnego oficjalnego smoka.\n\nHasło: „Smok — duma narodu!”",
      "rarity": "epic"
    }
  },
  {
    "id": "4e52024f-b9d6-4d6a-9ad9-82f732d42242",
    "is_picked": false,
    "slot_idx": 1,
    "card": {
      "id": 2,
      "name": "Piwo zamiast wody w szkolnych automatach",
      "description": "W każdej szkole i na każdej uczelni stoi automat z darmowym piwem, bo woda jest „zbyt nudna”.\n\nHasło: „Pij mądrze, głosuj na mnie!”",
      "rarity": "common"
    }
  },
  { "id": "a8e8f94f-...", "is_picked": false, "slot_idx": 2, "card": { "...": "..." } }
]
```

Jeśli któraś karta ma `is_picked: true` — kandydat już wybrał, pokaż ją jako „twój program”.

---

## Moja wybrana karta

`GET /game/card/me/picked/`

**Odpowiedź `200`:** jeden **CardDraw** (ten z `is_picked: true`).

```json
{
  "id": "0cd3242e-24ed-4724-a871-2926112c74bf",
  "is_picked": true,
  "slot_idx": 0,
  "card": { "id": 29, "name": "Smok w każdym mieście", "description": "...", "rarity": "epic" }
}
```

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `404` | `{"detail": "Picked player card not found"}` | Jeszcze nie wybrał albo nie jest kandydatem |

---

## Wybrać kartę

`POST /game/card/{id}/pick/`

`{id}` to `id` **wylosowanej karty** (CardDraw.id, UUID), a **nie** `card.id`.

Można tylko po starcie gry i przed pierwszą rundą, i tylko raz.

**Ciało zapytania:** brak.

**Odpowiedź `202`:** wybrany **CardDraw** z `is_picked: true`.

```json
{
  "id": "0cd3242e-24ed-4724-a871-2926112c74bf",
  "is_picked": true,
  "slot_idx": 0,
  "card": { "id": 29, "name": "Smok w każdym mieście", "description": "...", "rarity": "epic" }
}
```

Wszyscy w pokoju dostają przez socket `card_picked` z `{"player_id": "..."}`.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `400` | `["Cards can only be picked before the first round"]` | Gra się nie zaczęła albo trwają już rundy |
| `400` | `["Player dont have cards"]` | Gracz nie ma kart (nie jest kandydatem) |
| `400` | `["Card already picked"]` | Karta jest już wybrana |
| `404` | `{"detail": "Card draw not found"}` | Ten gracz nie ma takiej karty |

---

## Zagłosować

`POST /game/vote/`

Tylko w trakcie głosowania i tylko gracze, którzy nie są kandydatami. Jeden głos na gracza, nie można go zmienić.

**Ciało zapytania:**

```json
{ "candidate": "acceba28-3392-4334-90f4-5fce814fa94c" }
```

| Pole | Wymagane | Typ | Opis |
| --- | --- | --- | --- |
| `candidate` | tak | string (UUID) | `id` kandydata (gracza z rolą `kandydat`) |

**Odpowiedź `200`:** **Vote**

```json
{
  "id": "58424f48-c83c-4060-b964-1de37aa70c05",
  "round": {
    "id": "6ebe3980-00f7-4611-82d8-a2eeec63797e",
    "number": 3,
    "kind": "voting",
    "duration_sec": 120,
    "started_at": "2026-12-12T00:55:09.232464Z",
    "ends_at": "2026-12-12T00:57:09.232464Z",
    "is_over": false,
    "seconds_left": 119,
    "room": { "...": "RoomShort" },
    "candidate": null,
    "vote_progress": { "voted": 1, "total": 3 }
  },
  "voter": { "...": "Player (ty)" },
  "candidate": { "...": "Player (na kogo głosowałeś)" },
  "created_at": "2026-12-12T00:55:12.000000Z"
}
```

Wszyscy w pokoju dostają przez socket `vote_cast` z `{"voted": 1, "total": 3}`.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `400` | `["Game not started or already finished"]` | Gra nie trwa |
| `404` | `{"detail": "Voting round not started yet"}` | Głosowanie jeszcze się nie zaczęło |
| `400` | `["Round is over"]` | Czas głosowania minął |
| `404` | `{"detail": "Candidate not found"}` | Ten gracz nie jest kandydatem albo jest z innego pokoju |
| `400` | `{"candidate": ["Invalid pk \"...\" - object does not exist."]}` | Gracza z takim id w ogóle nie ma |
| `400` | `["Candidate cannot have a vote"]` | Głosuje kandydat |
| `400` | `["You already voted"]` | Już zagłosował. Można uznać, że głos został policzony |

---

## Wyniki

`GET /game/vote/result/`

Tylko po końcu gry (`room.status = "finished"`). Te same dane przychodzą przez socket w `game_finished`.

**Odpowiedź `200`:** **GameResults**

```json
{
  "candidates": [
    {
      "player": {
        "id": "acceba28-3392-4334-90f4-5fce814fa94c",
        "nickname": "Bartek",
        "avatar": "A_03",
        "is_ready": true,
        "balance": 1500000,
        "role": { "id": 1, "name": "Kandydat", "slug": "kandydat", "description": "...", "action_text": "...", "start_balance": 1500000 },
        "is_host": false
      },
      "votes": 2,
      "is_winner": true,
      "picked_card": { "id": 29, "name": "Smok w każdym mieście", "description": "...", "rarity": "epic" }
    },
    {
      "player": { "id": "517ebed3-...", "nickname": "Celina", "...": "..." },
      "votes": 1,
      "is_winner": false,
      "picked_card": { "id": 51, "name": "Prezydent na jeden dzień dla każdego", "description": "...", "rarity": "legendary" }
    }
  ],
  "voted": 3,
  "total": 3
}
```

`candidates` są już posortowane: pierwszy ma najwięcej głosów.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `400` | `["Game is not finished yet"]` | Gra jeszcze się nie skończyła |
