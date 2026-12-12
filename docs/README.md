# Prezydent GO! — dokumentacja API

Dokumentacja dla frontendu: jakie są endpointy, co do nich wysyłać i co zwracają.

| Plik | O czym |
| --- | --- |
| [Szybki start](#szybki-start) | Adresy, autoryzacja, format błędów |
| [game-flow.md](game-flow.md) | Jak przebiega gra krok po kroku i jakie zapytania kiedy wysyłać |
| [models.md](models.md) | Obiekty zwracane przez API (Room, Player, Card, Round…) |
| [api-room.md](api-room.md) | Pokoje: utworzyć, dołączyć, pobrać swój, wyrzucić gracza |
| [api-player.md](api-player.md) | Gracz: ja, gotowy / niegotowy, wyjście |
| [api-game.md](api-game.md) | Gra: start, rundy, karty, głosowanie, wyniki |
| [websocket.md](websocket.md) | Socket: jakie zdarzenia przychodzą i co w nich jest |
| [errors.md](errors.md) | Wszystkie teksty błędów, które może zwrócić backend |

Dokumentacja na żywo (zapytania można wysyłać prosto z przeglądarki): **http://localhost:8000/api/docs/** (Swagger).

## Szybki start

### Adresy

| Co | Adres |
| --- | --- |
| REST API | `http://localhost:8000/api/v1` |
| WebSocket | `ws://localhost:8000/ws/room/?token=<session_token>` |
| Swagger | `http://localhost:8000/api/docs/` |

Wszystkie ścieżki w dokumentacji są podane **względem** `/api/v1`. Na przykład `POST /room/` to `POST http://localhost:8000/api/v1/room/`.

> Ukośnik na końcu ścieżki jest obowiązkowy: `/room/me/`, a nie `/room/me`.

### Autoryzacja

Nie ma kont ani haseł. Kiedy gracz tworzy pokój albo do niego dołącza, backend zwraca `player.session_token`. To jest „login” gracza — zapisz go (np. w `localStorage`).

Do wszystkich pozostałych zapytań dodawaj nagłówek:

```
Authorization: Player <session_token>
```

Uwaga: słowo `Player`, a nie `Bearer` ani `Token`.

Token działa, dopóki gracz jest w pokoju. Po wyjściu (`DELETE /player/leave/`) albo wyrzuceniu token przestaje działać → backend zwróci `401`.

Pokoju nie trzeba przekazywać w zapytaniach: backend rozpoznaje go po tokenie. Kod pokoju jest potrzebny tylko raz — żeby dołączyć (`POST /room/{code}/join/`).

### Format zapytań i odpowiedzi

- Ciało zapytania i odpowiedzi to JSON (`Content-Type: application/json`).
- `id` pokoi, graczy, rund i wylosowanych kart to string UUID. Same karty (`card.id`) i role (`role.id`) mają `id` liczbowe.
- Daty to stringi ISO 8601 w UTC: `"2026-12-12T00:54:06.964008Z"`.
- Pieniądze (`balance`) to liczba całkowita.

### Format błędów

Są trzy rodzaje:

**1. Błąd logiki gry** (`400`) — tablica z tekstem:

```json
["Not all players are ready"]
```

**2. Źle wypełnione pola** (`400`) — obiekt „pole → lista błędów” (może być zagnieżdżony):

```json
{
  "room": { "name": ["This field may not be blank."] },
  "player": { "nickname": ["This field is required."] }
}
```

**3. Nie znaleziono / brak dostępu** (`401`, `403`, `404`) — obiekt z `detail`:

```json
{ "detail": "Room not found" }
```

| Kod | Kiedy |
| --- | --- |
| `400` | Nie można tego teraz zrobić (nie wszyscy gotowi, już zagłosowałeś…) albo złe pola |
| `401` | Brak nagłówka `Authorization` albo token jest zły / gracza już nie ma w pokoju |
| `403` | Akcja tylko dla hosta, a zapytanie wysłał ktoś inny |
| `404` | Pokój / runda / karta nie istnieje |

Pełna lista tekstów błędów jest w [errors.md](errors.md).

### Wszystkie endpointy w jednej tabeli

| Metoda | Ścieżka | Kto może | Co robi |
| --- | --- | --- | --- |
| `POST` | `/room/` | wszyscy | Utworzyć pokój (zostajesz hostem) |
| `POST` | `/room/{code}/join/` | wszyscy | Dołączyć do pokoju po kodzie |
| `GET` | `/room/me/` | gracz | Mój pokój ze wszystkimi graczami |
| `DELETE` | `/room/players/{player_id}/` | host | Wyrzucić gracza (tylko w lobby) |
| `GET` | `/player/me/` | gracz | Ja (z rolą i saldem) |
| `PATCH` | `/player/ready/` | gracz | Gotowy / niegotowy (tylko w lobby) |
| `DELETE` | `/player/leave/` | gracz | Wyjść z pokoju |
| `POST` | `/game/start/` | host | Rozpocząć grę: rozdać role i karty |
| `GET` | `/game/round/current/` | gracz | Bieżąca runda |
| `POST` | `/game/round/start/` | host | Następna runda / głosowanie / koniec gry |
| `GET` | `/game/card/me/` | gracz | Moje 3 karty (tylko kandydaci) |
| `GET` | `/game/card/me/picked/` | gracz | Moja wybrana karta |
| `POST` | `/game/card/{id}/pick/` | gracz | Wybrać kartę |
| `POST` | `/game/vote/` | gracz | Zagłosować na kandydata |
| `GET` | `/game/vote/result/` | gracz | Wyniki (po końcu gry) |
