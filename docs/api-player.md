# Gracz — `/player/`

Wszystkie zapytania wymagają tokena: `Authorization: Player <session_token>`. Obiekt **Player** jest opisany w [models.md](models.md).

---

## Ja

`GET /player/me/`

Bieżący gracz. Po starcie gry widać tu swoją rolę i saldo.

**Odpowiedź `200`:** **Player**

```json
{
  "id": "367c17b0-6bb1-47ff-bfbf-a7e59f3fbd37",
  "nickname": "Anna",
  "avatar": "A_02",
  "is_ready": true,
  "balance": 85000,
  "role": {
    "id": 3,
    "name": "Wyborca",
    "slug": "wyborca",
    "description": "Oceniaj odpowiedzi kandydatów, bierz udział w sondażach i zadecyduj o wyniku wyborów!",
    "action_text": "Oddaj decydujący głos w sondażu",
    "start_balance": 85000
  },
  "is_host": false
}
```

W lobby `role` = `null`, `balance` = `0`.

**Błędy:** `401` — token nie działa.

---

## Gotowy / niegotowy

`PATCH /player/ready/`

Działa tylko w lobby.

**Ciało zapytania:**

```json
{ "is_ready": true }
```

| Pole | Wymagane | Typ | Opis |
| --- | --- | --- | --- |
| `is_ready` | tak | boolean | `true` — gotowy, `false` — anuluj |

**Odpowiedź `200`:** zaktualizowany **Player**

```json
{
  "id": "367c17b0-6bb1-47ff-bfbf-a7e59f3fbd37",
  "nickname": "Anna",
  "avatar": "A_02",
  "is_ready": true,
  "balance": 0,
  "role": null,
  "is_host": false
}
```

Wszyscy w pokoju dostają przez socket `room_updated`.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `400` | `["Game already started"]` | Gra już się zaczęła |
| `400` | `{"is_ready": ["This field is required."]}` | Brak pola `is_ready` |

---

## Wyjść z pokoju

`DELETE /player/leave/`

**Ciało zapytania:** brak.

**Odpowiedź `204`:** bez ciała. Potem token przestaje działać — usuń go u siebie.

- Jeśli wyszedł host, hostem zostaje ten, kto dołączył najwcześniej.
- Jeśli pokój opustoszał — jest usuwany.
- Pozostali dostają `room_updated`.

**Błędy:**

| Kod | Ciało | Kiedy |
| --- | --- | --- |
| `400` | `["Can't leave during the game"]` | Gra trwa (`in_game`). W lobby i po grze wychodzić można |
