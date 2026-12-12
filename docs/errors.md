# Teksty błędów

Backend zwraca błędy po angielsku. Żeby pokazać graczowi zrozumiały tekst w jego języku, porównuj tekst błędu i podstawiaj swoje tłumaczenie.

Jak wyglądają błędy — w [README.md](README.md#format-błędów). W skrócie:

- `["tekst"]` — błąd logiki gry (`400`);
- `{"detail": "tekst"}` — nie znaleziono / brak dostępu (`401`, `403`, `404`);
- `{"pole": ["tekst"]}` — źle wypełnione pola (`400`).

## Autoryzacja i dostęp

| Kod | Tekst | Kiedy |
| --- | --- | --- |
| `401` | `Authentication credentials were not provided.` | Brak nagłówka `Authorization` |
| `401` | `Invalid player token` | Token jest zły albo gracz wyszedł / został wyrzucony |
| `403` | `You do not have permission to perform this action.` | Akcja tylko dla hosta |

## Pokój i lobby

| Kod | Tekst | Endpoint |
| --- | --- | --- |
| `404` | `Room not found` | `POST /room/{code}/join/` |
| `400` | `Room is full` | `POST /room/{code}/join/` |
| `400` | `Game already started` | `POST /room/{code}/join/`, `PATCH /player/ready/` |
| `400` | `Can't kick during the game` | `DELETE /room/players/{id}/` |
| `400` | `Can't kick yourself` | `DELETE /room/players/{id}/` |
| `404` | `Player not in this room` | `DELETE /room/players/{id}/` |
| `400` | `Can't leave during the game` | `DELETE /player/leave/` |

## Start i rundy

| Kod | Tekst | Endpoint |
| --- | --- | --- |
| `400` | `Game already started or finished` | `POST /game/start/` |
| `400` | `Not all players are ready` | `POST /game/start/` |
| `400` | `Need at least 5 players` | `POST /game/start/` |
| `400` | `Not enough cards in the deck` | `POST /game/start/` |
| `400` | `The game is not in progress` | `POST /game/round/start/` |
| `400` | `Not all candidates have picked a card` | `POST /game/round/start/` |
| `400` | `Current round is not over yet` | `POST /game/round/start/` |
| `404` | `Round not found` | `GET /game/round/current/` (nie było jeszcze rund — to nie jest błąd) |

## Karty

| Kod | Tekst | Endpoint |
| --- | --- | --- |
| `400` | `Cards can only be picked before the first round` | `POST /game/card/{id}/pick/` |
| `400` | `Player dont have cards` | `POST /game/card/{id}/pick/` |
| `400` | `Card already picked` | `POST /game/card/{id}/pick/` |
| `404` | `Card draw not found` | `POST /game/card/{id}/pick/` |
| `404` | `Picked player card not found` | `GET /game/card/me/picked/` |

## Głosowanie i wyniki

| Kod | Tekst | Endpoint |
| --- | --- | --- |
| `400` | `Game not started or already finished` | `POST /game/vote/` |
| `404` | `Voting round not started yet` | `POST /game/vote/` |
| `400` | `Round is over` | `POST /game/vote/` |
| `404` | `Candidate not found` | `POST /game/vote/` |
| `400` | `Candidate cannot have a vote` | `POST /game/vote/` |
| `400` | `You already voted` | `POST /game/vote/` |
| `400` | `Game is not finished yet` | `GET /game/vote/result/` |

## Błędy pól

To standardowe teksty Django REST Framework. Zwykle wystarczy podświetlić je przy właściwym polu.

| Tekst | Kiedy |
| --- | --- |
| `This field is required.` | Pole nie zostało wysłane |
| `This field may not be blank.` | Wysłano pusty string |
| `Ensure this field has no more than N characters.` | Za długa wartość |
| `Must be a valid boolean.` | W `is_ready` jest coś innego niż `true` / `false` |
| `Invalid pk "..." - object does not exist.` | W `candidate` jest id gracza, który nie istnieje |
