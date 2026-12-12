# Jak przebiega gra

Status pokoju (`room.status`) mówi, na jakim ekranie powinien być gracz:

| `status` | Ekran |
| --- | --- |
| `lobby` | Lobby: gracze się zbierają i klikają „gotowy” |
| `in_game` | Gra: wybór kart, przemówienia, głosowanie |
| `finished` | Wyniki |

## Krok po kroku

### 1. Lobby

1. Host tworzy pokój: `POST /room/` → dostaje `room.code` i swój `session_token`.
2. Pozostali dołączają po kodzie: `POST /room/{code}/join/` → każdy dostaje swój `session_token`.
3. Każdy łączy się z socketem `ws://localhost:8000/ws/room/?token=...` — wtedy lobby odświeża się samo (zdarzenie `room_updated`).
4. Każdy klika „gotowy”: `PATCH /player/ready/` z `{"is_ready": true}`.
5. Host może wyrzucić gracza: `DELETE /room/players/{player_id}/`.

Żeby zacząć, potrzeba **co najmniej 5 graczy** i **wszyscy muszą być gotowi** (host też).

### 2. Start gry

Host: `POST /game/start/`. Backend:

- zmienia status pokoju na `in_game`;
- rozdaje role (`role`) i saldo startowe (`balance`);
- daje każdemu **kandydatowi** 3 losowe karty programu.

Wszyscy dostają przez socket `game_started` (w nim pokój już z rolami). Swoją rolę można też pobrać z `GET /player/me/`.

Role:

| `role.slug` | Kto | Co robi w grze |
| --- | --- | --- |
| `kandydat` | Kandydat | Wybiera kartę programu i przemawia. **Nie głosuje** |
| `telewizja` | Telewizja | Głosuje |
| `wyborca` | Wyborca | Głosuje |

Ile jakich ról:

| Graczy | Kandydaci | Telewizja | Wyborcy |
| --- | --- | --- | --- |
| 5 | 2 | 1 | 2 |
| 6–7 | 2 | 1 | reszta |
| 8–9 | 3 | 2 | reszta |
| 10+ | 4 | 3 | reszta |

Role są widoczne dla wszystkich — tak ma być.

### 3. Wybór kart (przed pierwszą rundą)

1. Kandydat pobiera swoje karty: `GET /game/card/me/` (3 sztuki).
2. Wybiera jedną: `POST /game/card/{id}/pick/`. Wybrać można tylko raz.
3. Pozostali widzą przez socket `card_picked` (`{"player_id": ...}`) — kto już wybrał.

U graczy, którzy nie są kandydatami, `GET /game/card/me/` zwraca pustą tablicę `[]`.

### 4. Rundy przemówień

Host klika `POST /game/round/start/`. Pierwszą rundę można zacząć dopiero, gdy **wszyscy kandydaci wybrali kartę**.

- Każda runda to przemówienie jednego kandydata (`round.kind = "speech"`, kto przemawia — `round.candidate`). Kolejność jest losowa.
- Runda trwa **30 sekund**. Czas liczy serwer: `seconds_left` — ile zostało, `is_over` — czy runda się skończyła.
- Następną rundę host może zacząć dopiero, gdy skończy się bieżąca (inaczej `400 Current round is not over yet`).
- Wszyscy dostają przez socket `round_started` z nową rundą.

Po ponownym wejściu na stronę bieżąca runda: `GET /game/round/current/` (`404`, jeśli rund jeszcze nie było).

### 5. Głosowanie

Kiedy wszyscy kandydaci przemówili, następne `POST /game/round/start/` zaczyna głosowanie (`round.kind = "voting"`, `candidate = null`).

- Trwa **120 sekund**.
- Głosują wszyscy oprócz kandydatów: `POST /game/vote/` z `{"candidate": "<id kandydata>"}`. Jeden głos na gracza.
- Po każdym głosie wszyscy dostają `vote_cast` z `{"voted": 2, "total": 3}`. Ten sam postęp jest w `round.vote_progress`.

### 6. Koniec gry

Host jeszcze raz klika `POST /game/round/start/` — gra się kończy (odpowiedź `201` bez ciała). Można to zrobić:

- gdy skończył się czas głosowania, **albo**
- wcześniej, jeśli **wszyscy już zagłosowali** (`vote_progress.voted == vote_progress.total`).

Status pokoju zmienia się na `finished`, wszyscy dostają `game_finished` z wynikami. Te same wyniki: `GET /game/vote/result/`.

Zwycięzca to kandydat z największą liczbą głosów (`is_winner: true`). Przy remisie zwycięzców jest kilku. Jeśli nikt nie zagłosował — nie ma zwycięzcy.

### 7. Wyjście

`DELETE /player/leave/` — gracz wychodzi, jego token przestaje działać. W trakcie gry (`in_game`) wyjść nie można, w lobby i po grze — można.

- Jeśli wyszedł host, hostem zostaje gracz, który dołączył najwcześniej.
- Jeśli wyszli wszyscy — pokój jest usuwany.

## Ściąga dla hosta: co robi `POST /game/round/start/`

| Teraz | Wynik |
| --- | --- |
| Nie było jeszcze rund | Pierwsza runda przemówień (wszyscy muszą wybrać karty) |
| Trwa przemówienie i nie wszyscy już przemawiali | Następne przemówienie |
| Trwa przemówienie ostatniego kandydata | Zaczyna się głosowanie |
| Trwa głosowanie | Koniec gry, odpowiedź `201` bez ciała |
