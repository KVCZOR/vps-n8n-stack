# Serwer VPS pod automatyzacje n8n

Konfiguracja i instrukcja postawienia własnego serwera z n8n: od czystego Ubuntu 24.04 do usług dostępnych przez HTTPS, z zaporą i alertami.

**Stan:** serwer uruchomiłem i przetestowałem 09.11.2026. Serwer nie jest teraz uruchomiony, a repo zawiera jego konfigurację i instrukcję, jak go odtworzyć. Powstał pod nową wersję automatyzacji codziennego researchu artykułów.

## Z czego się składa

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

Serwer zainstalowałem z pomocą AI. Claude przygotował konfigurację i instrukcję, a ja według niej ręcznie wykonałem wszystkie kroki na serwerze.

## Czego jeszcze w nim nie ma

- automatycznych kopii zapasowych,
- właściwej automatyzacji researchu.
