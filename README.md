# Serwer VPS pod automatyzacje n8n

Konfiguracja i instrukcja postawienia własnego serwera z n8n: od czystego Ubuntu 24.04 do usług działających za HTTPS, z zaporą i alertami.

**Stan na 09.11.2026:** serwer postawiony według tej instrukcji, testy końcowe przeszły. Automatyzacja, dla której powstał (codzienny research artykułów), nie jest jeszcze zbudowana.

## Co działa na serwerze

| Usługa | Do czego służy | Dostęp z internetu |
| --- | --- | --- |
| Caddy | certyfikaty TLS, przekierowanie na HTTPS, dodatkowe hasło do paneli | porty 80 i 443 |
| n8n | uruchamianie automatyzacji | przez Caddy, za hasłem |
| PocketBase | baza danych i API | API przez Caddy, panel za hasłem |
| extractor (FastAPI) | szkielet usługi do pobierania treści, na razie tylko `/health` | brak, tylko sieć Docker |

## Zabezpieczenia

- logowanie SSH tylko kluczem, bez hasła i bez konta root,
- zapora `ufw` przepuszcza tylko SSH, 80 i 443,
- automatyczne poprawki bezpieczeństwa systemu,
- sekrety poza repozytorium, w repo jest tylko [pusty wzór](infra/.env.example),
- przypięte wersje obrazów i limity pamięci dla każdej usługi.

## Co sprawdziłem po instalacji

- panele bez hasła zwracają 401, a API odpowiada 200,
- HTTP przekierowuje na HTTPS (308),
- porty n8n i PocketBase są niedostępne z zewnątrz,
- seria błędnych logowań kończy się blokadą (429),
- testowy alert z n8n dotarł na Telegram, a Healthchecks.io zgłosił symulowaną awarię.

## Pliki

- [docs/instalacja.md](docs/instalacja.md): instalacja krok po kroku, ze sprawdzeniem i wycofaniem zmian,
- [infra/](infra/): `docker-compose.yml`, `Caddyfile` i wzór zmiennych,
- [pocketbase/](pocketbase/) i [extractor/](extractor/): obrazy dwóch usług.

## Mój udział i udział AI

Konfigurację i instrukcję przygotował Claude według moich decyzji. Ja wykonałem instalację na serwerze: wpisywałem komendy, sprawdzałem wyniki, założyłem konta i ustawiłem DNS.

## Czego jeszcze brakuje

- automatycznych kopii zapasowych,
- właściwej automatyzacji researchu.
