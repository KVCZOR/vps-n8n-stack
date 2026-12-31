# Instalacja VPS od zera (OVH, Ubuntu 24.04)

Instalacja od czystego systemu do działającego stosu. Ta sama procedura służy do odtworzenia serwera. Przy krokach podano, jak je sprawdzić, a tam, gdzie to możliwe, jak je wycofać.

W przykładach domena to `example.com`, a adres serwera `203.0.113.10`. Podstaw własne wartości.

## 0. Nowy klucz SSH (na Twoim komputerze, raz)

```bash
ssh-keygen -t ed25519 -C "moj-vps" -f ~/.ssh/moj_vps
```

Ustaw hasło klucza. **Od razu zapisz w menedżerze haseł** zawartość `~/.ssh/moj_vps` (klucz prywatny) i jego hasło. To jedyna kopia: bez niej tracisz dostęp do serwera.

## 1. Reinstalacja systemu (panel OVH)

Panel OVH → Bare Metal Cloud → VPS → Twój VPS → Reinstaluj. Wybierz Ubuntu 24.04 i dodaj klucz publiczny: zawartość `~/.ssh/moj_vps.pub`.

- **Nieodwracalne:** dysk zostaje wyczyszczony ze wszystkimi danymi.
- **Sprawdzenie:** w panelu status VPS „Uruchomiony”, a na e-mail przychodzi potwierdzenie z nazwą użytkownika (zwykle `ubuntu`).

## 2. Połączenie

Na Twoim komputerze dopisz do `~/.ssh/config`:

```
Host moj-vps
  HostName 203.0.113.10
  User ubuntu
  IdentityFile ~/.ssh/moj_vps
```

Potem `ssh moj-vps`. Wszystkie dalsze kroki wykonujesz na VPS, chyba że zaznaczono inaczej.

## 3. Aktualizacje i firewall

```bash
sudo apt update && sudo apt -y full-upgrade
sudo apt -y install ufw unattended-upgrades
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443
sudo ufw enable
```

- **Sprawdzenie:** `sudo ufw status` pokazuje tylko OpenSSH, 80 i 443.
- **Wycofanie:** `sudo ufw disable`.

`unattended-upgrades` instaluje automatycznie poprawki bezpieczeństwa systemu.

## 4. SSH tylko kluczem

```bash
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin no\n' \
  | sudo tee /etc/ssh/sshd_config.d/00-moj-vps.conf
sudo sshd -t && sudo systemctl reload ssh
```

Prefiks `00-` jest celowy. SSH bierze pierwszą napotkaną wartość, a obraz OVH może mieć `50-cloud-init.conf` z `PasswordAuthentication yes`.

- **Sprawdzenie 1:** `sudo sshd -T | grep -Ei '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin) '` pokazuje trzy razy `no`.
- **Sprawdzenie 2:** **nie zamykając bieżącej sesji**, w drugim terminalu wykonaj `ssh moj-vps`. Musi się zalogować.
- **Wycofanie:** `sudo rm /etc/ssh/sshd_config.d/00-moj-vps.conf && sudo systemctl reload ssh`. W razie blokady pomoże konsola KVM w panelu OVH.

## 5. Docker (oficjalne repozytorium)

```bash
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt update
sudo apt -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker ubuntu
```

Wyloguj się i zaloguj ponownie.

- **Sprawdzenie:** `docker compose version` i `uname -m`. Wynik `uname -m` musi brzmieć `x86_64`, bo obraz PocketBase jest budowany dla amd64.

## 6. Repozytorium (klucz tylko do odczytu)

Na VPS:

```bash
ssh-keygen -t ed25519 -N "" -C "moj-vps-deploy" -f ~/.ssh/github_deploy
printf 'Host github.com\n  IdentityFile ~/.ssh/github_deploy\n' >> ~/.ssh/config
cat ~/.ssh/github_deploy.pub
```

Na Twoim komputerze: zapisz wypisany klucz do pliku `deploy.pub`, potem `gh repo deploy-key add deploy.pub -R KVCZOR/vps-n8n-stack --title moj-vps`. Klucz ma dostęp tylko do odczytu.

Na VPS:

```bash
git clone git@github.com:KVCZOR/vps-n8n-stack.git ~/vps-n8n-stack
```

## 7. DNS (Cloudflare)

Rekordy A, oba z ustawieniem **DNS only** (szara chmurka), żeby Caddy sam wystawił certyfikaty:

- `api` → IP VPS;
- `n8n` → IP VPS.

- **Sprawdzenie:** `getent hosts api.example.com` zwraca IP VPS.

## 8. Sekrety

```bash
cd ~/vps-n8n-stack/infra
cp .env.example .env && chmod 600 .env
openssl rand -hex 32                     # wartość N8N_ENCRYPTION_KEY
docker run --rm -it caddy:2.11.7-alpine caddy hash-password   # pyta o hasło, nie zostawia go w historii
nano .env
```

Uzupełnij według komentarzy w pliku: `DOMAIN=example.com`, e-mail, login, hash w pojedynczych cudzysłowach, klucz n8n. **Każdą wartość zapisz w menedżerze haseł**, a `N8N_ENCRYPTION_KEY` przede wszystkim.

## 9. Start

```bash
docker compose up -d --build
docker compose ps
```

- **Sprawdzenie:** wszystkie 4 usługi `Up`, a `pocketbase` i `extractor` dodatkowo `healthy` (do 1 min).
- **Wycofanie:** `docker compose stop`. Dane w wolumenach zostają.

## 10. Pierwsze logowanie

- **PocketBase:** utwórz konto superusera. Hasło losowe, co najmniej 20 znaków, z menedżera haseł.

  ```bash
   docker compose exec pocketbase /pb/pocketbase superuser upsert TWOJ_EMAIL 'HASLO' --dir=/pb/pb_data
  ```

  Spacja na początku komendy jest celowa: bash (domyślne `HISTCONTROL=ignoreboth` w Ubuntu) nie zapisze jej wtedy w historii, więc hasło nie zostanie w `~/.bash_history`.

  Potem `https://api.example.com/_/`: najpierw hasło Caddy, potem logowanie PocketBase. W Settings → Application włącz rate limiting i zaufany nagłówek `X-Forwarded-For`.
- **n8n:** `https://n8n.example.com` → hasło Caddy → utworzenie konta właściciela.

## 11. Testy końcowe (z Twojego komputera)

```bash
curl -sI https://api.example.com/_/ | head -1           # 401
curl -sI https://n8n.example.com/ | head -1             # 401
curl -s  https://api.example.com/api/health             # 200 i JSON
curl -sI http://api.example.com/ | head -1              # 308 (przekierowanie na HTTPS)
curl -m5 http://203.0.113.10:8090/api/health          # timeout
```

Na VPS:

```bash
docker compose exec caddy wget -qO- http://extractor:8000/health   # {"status":"ok","version":"0.1.0"}
sudo ss -tlnp                                                       # nasłuch tylko 22, 80, 443
```

Na koniec testowy alert z n8n na Telegram i ping do Healthchecks.io.
