# WebSocket

Przez socket backend **sam wysyła** zmiany w pokoju, żeby ekrany odświeżały się bez ciągłych zapytań. Klient nic do socketu nie wysyła — wszystkie akcje idą przez REST.

## Połączenie

```
ws://localhost:8000/ws/room/?token=<session_token>
```

Token jest ten sam co w nagłówku `Authorization`, tylko przekazywany w adresie (WebSocket w przeglądarce nie umie wysyłać nagłówków).

```js
const socket = new WebSocket(`ws://localhost:8000/ws/room/?token=${token}`);

socket.onmessage = (message) => {
  const { type, data } = JSON.parse(message.data);
  switch (type) {
    case 'room_updated':
      // ...
      break;
  }
};
```

Socket sam zna pokój gracza: zdarzenia przychodzą tylko z niego.

## Format wiadomości

Każda wiadomość to JSON:

```json
{ "type": "<nazwa zdarzenia>", "data": { "...": "..." } }
```

## Zdarzenia

| `type` | Kiedy | `data` |
| --- | --- | --- |
| `room_updated` | Ktoś dołączył, wyszedł, został wyrzucony, zmienił „gotowy”, zmienił się host | **Room** (cały pokój z graczami) |
| `player_kicked` | Host wyrzucił gracza | `{"player_id": "<uuid>"}` |
| `game_started` | Host rozpoczął grę | **Room** (już z rolami i saldem, `status: "in_game"`) |
| `card_picked` | Kandydat wybrał kartę | `{"player_id": "<uuid>"}` — jaką kartę, nie jest podane |
| `round_started` | Zaczęła się nowa runda (przemówienie albo głosowanie) | **Round** |
| `vote_cast` | Ktoś zagłosował | **VoteProgress**: `{"voted": 2, "total": 3}` — na kogo, nie jest podane |
| `game_finished` | Host zakończył grę | **GameResults** |

Obiekty są opisane w [models.md](models.md).

Przykłady:

```json
{ "type": "player_kicked", "data": { "player_id": "367c17b0-6bb1-47ff-bfbf-a7e59f3fbd37" } }
```

```json
{ "type": "vote_cast", "data": { "voted": 2, "total": 3 } }
```

```json
{
  "type": "round_started",
  "data": {
    "id": "d2891086-cea0-49ac-91a5-5a4d01df2764",
    "number": 1,
    "kind": "speech",
    "duration_sec": 30,
    "started_at": "2026-12-12T00:54:06.964008Z",
    "ends_at": "2026-12-12T00:54:36.964008Z",
    "is_over": false,
    "seconds_left": 30,
    "room": { "id": "b92261ff-...", "name": "Belweder", "code": "8F5SB", "max_players": 8, "status": "in_game" },
    "candidate": { "id": "517ebed3-...", "nickname": "Celina", "...": "..." },
    "vote_progress": null
  }
}
```

## Kody zamknięcia

| Kod | Powód | Co zrobić |
| --- | --- | --- |
| `4001` | Brak tokena albo jest zły | Usunąć token, wrócić na ekran główny |
| `4003` | Zostałeś wyrzucony | Usunąć token, wrócić na ekran główny, pokazać „zostałeś wyrzucony” |
| inne | Zerwane połączenie, restart serwera | Połączyć się ponownie po kilku sekundach |

## Wskazówki

- **Rozłączenie to nie wyjście.** Jeśli zamkniesz kartę, gracz zostaje w pokoju i może połączyć się ponownie z tym samym tokenem. Wyjść można tylko przez `DELETE /player/leave/`.
- **Zdarzenia z czasu rozłączenia przepadają.** Po ponownym połączeniu pobierz jeszcze raz `GET /room/me/` i `GET /game/round/current/`, żeby niczego nie przegapić. Postęp głosowania po odświeżeniu jest w `round.vote_progress`.
- **Odpowiedź REST i zdarzenie mogą przyjść obie.** Na przykład host zaczyna rundę: dostanie Round i w odpowiedzi na `POST /game/round/start/`, i w `round_started`. To te same dane, obsługuj je tak samo.
