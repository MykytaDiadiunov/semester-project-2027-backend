# Obiekty API

Tutaj są opisane obiekty, które zwraca backend. W opisie endpointów odwołujemy się do nich po nazwie, np. „zwraca **Room**”.

## Player — gracz

```json
{
  "id": "367c17b0-6bb1-47ff-bfbf-a7e59f3fbd37",
  "nickname": "Anna",
  "avatar": "A_02",
  "is_ready": true,
  "balance": 85000,
  "role": { "...": "PlayerRole albo null" },
  "is_host": false
}
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `id` | string (UUID) | id gracza |
| `nickname` | string | Pseudonim, do 50 znaków |
| `avatar` | string | Klucz awatara, wysyła go frontend (np. `"A_02"`). Backend go nie sprawdza, tylko zapisuje |
| `is_ready` | boolean | Czy kliknął „gotowy” w lobby |
| `balance` | number | Pieniądze. W lobby `0`, przy starcie gry ustawiane jest saldo startowe roli |
| `role` | PlayerRole \| null | Rola. W lobby `null` |
| `is_host` | boolean | Czy ten gracz jest hostem |

### Player z tokenem

Tylko w odpowiedzi na utworzenie pokoju i dołączenie do niego — ten sam Player plus pole:

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `session_token` | string | Token do nagłówka `Authorization: Player <token>`. **Zapisz go** |

## PlayerRole — rola

```json
{
  "id": 3,
  "name": "Wyborca",
  "slug": "wyborca",
  "description": "Oceniaj odpowiedzi kandydatów, bierz udział w sondażach i zadecyduj o wyniku wyborów!",
  "action_text": "Oddaj decydujący głos w sondażu",
  "start_balance": 85000
}
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `id` | number | id roli |
| `name` | string | Nazwa do wyświetlenia |
| `slug` | string | `"kandydat"`, `"telewizja"` albo `"wyborca"` — wygodnie po nim sprawdzać rolę w kodzie |
| `description` | string | Opis roli |
| `action_text` | string | Krótkie zadanie gracza |
| `start_balance` | number | Pieniądze na start: kandydat 1 500 000, telewizja 3 800 000, wyborca 85 000 |

## Room — pokój

```json
{
  "id": "b92261ff-95f8-42ac-ae12-8909a7aa0a8d",
  "name": "Belweder",
  "code": "8F5SB",
  "max_players": 8,
  "status": "lobby",
  "host": { "...": "Player" },
  "players": [{ "...": "Player" }]
}
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `id` | string (UUID) | id pokoju |
| `name` | string | Nazwa, do 100 znaków |
| `code` | string | Kod do dołączenia: 5 znaków z `ABCDEFGHJKMNPQRSTUVWXYZ23456789` (bez podobnych 0/O, 1/I/L). Wielkość liter przy dołączaniu nie ma znaczenia |
| `max_players` | number | Maksymalna liczba graczy (domyślnie 20) |
| `status` | string | `"lobby"`, `"in_game"` albo `"finished"` |
| `host` | Player \| null | Host |
| `players` | Player[] | Wszyscy gracze w pokoju, łącznie z hostem |

### RoomShort — pokój bez graczy

Używany wewnątrz rundy. Te same pola, ale bez `host` i `players`:

```json
{ "id": "b92261ff-...", "name": "Belweder", "code": "8F5SB", "max_players": 8, "status": "in_game" }
```

## Card — karta programu

```json
{
  "id": 29,
  "name": "Smok w każdym mieście",
  "description": "Kraków ma Smoka Wawelskiego, więc każde miasto dostanie własnego oficjalnego smoka.\n\nHasło: „Smok — duma narodu!”",
  "rarity": "epic"
}
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `id` | number | id karty |
| `name` | string | Nazwa programu |
| `description` | string | Opis. W środku jest nowa linia `\n\n` i hasło (`Hasło: …`) — wyświetlaj z `white-space: pre-line` |
| `rarity` | string | `"common"`, `"epic"` albo `"legendary"` |

## CardDraw — karta wylosowana przez gracza

Opakowanie na Card: która karta należy do którego gracza i czy została wybrana.

```json
{
  "id": "0cd3242e-24ed-4724-a871-2926112c74bf",
  "is_picked": false,
  "slot_idx": 0,
  "card": { "...": "Card" }
}
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `id` | string (UUID) | id **wylosowanej karty** — właśnie to wysyłaj w `POST /game/card/{id}/pick/` (a nie `card.id`) |
| `is_picked` | boolean | Czy gracz wybrał tę kartę |
| `slot_idx` | number | Pozycja karty: `0`, `1` albo `2` |
| `card` | Card | Sama karta |

## Round — runda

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
  "room": { "...": "RoomShort" },
  "candidate": { "...": "Player" },
  "vote_progress": null
}
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `id` | string (UUID) | id rundy |
| `number` | number | Numer rundy: 1, 2, 3… Głosowanie ma ostatni numer |
| `kind` | string | `"speech"` — przemówienie, `"voting"` — głosowanie |
| `duration_sec` | number | Długość rundy: 30 dla przemówienia, 120 dla głosowania |
| `started_at` / `ends_at` | string (data) | Kiedy się zaczęła / skończy |
| `is_over` | boolean | Czy czas się skończył |
| `seconds_left` | number | Ile sekund zostało (liczba całkowita, nie mniej niż 0) |
| `room` | RoomShort | Pokój |
| `candidate` | Player \| null | Kto przemawia. W głosowaniu `null` |
| `vote_progress` | VoteProgress \| null | Ile osób już zagłosowało. Tylko w głosowaniu, w przemówieniu `null` |

> **Timer.** Lepiej liczyć od `seconds_left`, a nie od `ends_at`: jeśli zegar w telefonie źle chodzi, `ends_at` pokaże zły czas. Zapamiętaj `Date.now() + seconds_left * 1000` i odliczaj do tego momentu.

## VoteProgress — postęp głosowania

```json
{ "voted": 2, "total": 3 }
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `voted` | number | Ile osób już zagłosowało |
| `total` | number | Ile osób w ogóle może głosować (wszyscy oprócz kandydatów) |

## Vote — głos

Odpowiedź na głosowanie.

```json
{
  "id": "58424f48-c83c-4060-b964-1de37aa70c05",
  "round": { "...": "Round" },
  "voter": { "...": "Player" },
  "candidate": { "...": "Player" },
  "created_at": "2026-12-12T00:55:12.000000Z"
}
```

## GameResults — wyniki gry

```json
{
  "candidates": [
    {
      "player": { "...": "Player" },
      "votes": 2,
      "is_winner": true,
      "picked_card": { "...": "Card albo null" }
    },
    {
      "player": { "...": "Player" },
      "votes": 1,
      "is_winner": false,
      "picked_card": { "...": "Card albo null" }
    }
  ],
  "voted": 3,
  "total": 3
}
```

| Pole | Typ | Co to jest |
| --- | --- | --- |
| `candidates` | array | Wszyscy kandydaci, **już posortowani** po głosach (od największej liczby) |
| `candidates[].player` | Player | Kandydat |
| `candidates[].votes` | number | Ile dostał głosów |
| `candidates[].is_winner` | boolean | Czy wygrał. Przy remisie `true` ma kilku. Jeśli wszyscy mają 0 głosów — `false` u wszystkich |
| `candidates[].picked_card` | Card \| null | Jaki program wybrał (zwykła Card, nie CardDraw) |
| `voted` | number | Ile osób zagłosowało |
| `total` | number | Ile osób mogło głosować |
