# Pokoje — `/room/`

Obiekty **Room** i **Player** są opisane w [models.md](models.md).

---

## Utworzyć pokój

`POST /room/` — autoryzacja **niepotrzebna**

Tworzy pokój i gracza-hosta. Odpowiedź zawiera token hosta.

**Ciało zapytania:**

```json
{
  "room": {
    "name": "Belweder",
    "max_players": 8
  },
  "player": {
    "nickname": "Mykyta",
    "avatar": "A_01"
  }
}
```

| Pole | Wymagane | Typ | Opis |
| --- | --- | --- | --- |
| `room.name` | tak | string | Nazwa pokoju, do 100 znaków |
| `room.max_players` | nie | number | Maksymalna liczba graczy, domyślnie 20 |
| `player.nickname` | tak | string | Pseudonim hosta, do 50 znaków |
| `player.avatar` | tak | string | Klucz awatara, do 200 znaków |

**Odpowiedź `201`:**

```json
{
  "room": {
    "id": "b92261ff-95f8-42ac-ae12-8909a7aa0a8d",
    "name": "Belweder",
    "code": "8F5SB",
    "max_players": 8,
    "status": "lobby",
    "host": {
      "id": "e4797776-ec40-45d4-a157-61166f91b51d",
      "nickname": "Mykyta",
      "avatar": "A_01",
      "is_ready": false,
      "balance": 0,
      "role": null,
      "is_host": true
    },
    "players": [
      {
        "id": "e4797776-ec40-45d4-a157-61166f91b51d",
        "nickname": "Mykyta",
        "avatar": "A_01",
        "is_ready": false,
        "balance": 0,
        "role": null,
        "is_host": true
      }
    ]
  },
  "player": {
    "id": "e4797776-ec40-45d4-a157-61166f91b51d",
    "nickname": "Mykyta",
    "avatar": "A_01",
    "is_ready": false,
    "balance": 0,
    "role": null,
    "is_host": true,
    "session_token": "PXxFF1Xa2OsfsN44jcxBsl2CdAmaefwZEwLsAGLwJ7E"
  }
}
```

`player` to ty. Zapisz `player.session_token`, a `room.code` pokaż innym, żeby mogli dołączyć.

**Błędy:**

- `400` — niewypełnione pola:
  ```json
  { "room": { "name": ["This field may not be blank."] }, "player": { "avatar": ["This field is required."] } }
  ```

---

## Dołączyć do pokoju

`POST /room/{code}/join/` — autoryzacja **niepotrzebna**

`{code}` to kod pokoju, np. `8F5SB`. Wielkość liter nie ma znaczenia (`8f5sb` też zadziała).

**Ciało zapytania:**

```json
{
  "nickname": "Anna",
  "avatar": "A_02"
}
```

| Pole | Wymagane | Typ | Opis |
| --- | --- | --- | --- |
| `nickname` | tak | string | Pseudonim, do 50 znaków |
| `avatar` | tak | string | Klucz awatara |

**Odpowiedź `201`:** taka sama jak przy tworzeniu pokoju — `{ "room": Room, "player": Player z tokenem }`. W `room.players` jest już nowy gracz.

Pozostali gracze w pokoju dostają przez socket `room_updated`.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `404` | `{"detail": "Room not found"}` | Nie ma pokoju z takim kodem |
| `400` | `["Game already started"]` | Gra już trwa albo się skończyła |
| `400` | `["Room is full"]` | Osiągnięto `max_players` |
| `400` | `{"nickname": ["This field is required."]}` | Niewypełnione pola |

---

## Mój pokój

`GET /room/me/` — potrzebny token

Pokój, w którym jest teraz gracz, ze wszystkimi graczami. Przydaje się, żeby odtworzyć ekran po odświeżeniu strony: po `status` widać, dokąd przenieść gracza (`lobby` → lobby, `in_game` → gra, `finished` → wyniki).

**Odpowiedź `200`:** **Room**

```json
{
  "id": "b92261ff-95f8-42ac-ae12-8909a7aa0a8d",
  "name": "Belweder",
  "code": "8F5SB",
  "max_players": 8,
  "status": "lobby",
  "host": { "id": "e4797776-...", "nickname": "Mykyta", "avatar": "A_01", "is_ready": true, "balance": 0, "role": null, "is_host": true },
  "players": [
    { "id": "e4797776-...", "nickname": "Mykyta", "avatar": "A_01", "is_ready": true, "balance": 0, "role": null, "is_host": true },
    { "id": "367c17b0-...", "nickname": "Anna", "avatar": "A_02", "is_ready": true, "balance": 0, "role": null, "is_host": false }
  ]
}
```

**Błędy:** `401` — brak tokena albo już nie działa (gracz wyszedł / został wyrzucony). Wtedy przenieś gracza na ekran główny.

---

## Wyrzucić gracza

`DELETE /room/players/{player_id}/` — tylko **host**

`{player_id}` to `id` gracza z `room.players`.

**Ciało zapytania:** brak.

**Odpowiedź `204`:** bez ciała.

Co dzieje się dalej (przez socket):

- wszyscy dostają `player_kicked` z `{"player_id": "..."}`, a potem `room_updated`;
- u wyrzuconego socket zamyka się z kodem `4003`, jego token przestaje działać.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `403` | `{"detail": "You do not have permission to perform this action."}` | Nie jesteś hostem |
| `400` | `["Can't kick during the game"]` | Gra już się zaczęła |
| `400` | `["Can't kick yourself"]` | Host próbuje wyrzucić samego siebie |
| `404` | `{"detail": "Player not in this room"}` | Nie ma takiego gracza w twoim pokoju |
