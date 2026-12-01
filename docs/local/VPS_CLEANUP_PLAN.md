# VPS cleanup plan (Media Factory only)

**Gate:** §3 runs only after (a) the laptop restore is verified (`MIGRATION_VALIDATION_REPORT.md`), (b) the export
archive and its checksum are stored on the laptop and one external drive, (c) the owner approves the exact scope
in writing. Never `docker system prune`, never touch other compose projects, AMW Trading, BagMitra, Digital
Marketplace, nginx, firewall, SSH or certificates. The owner runs every command; outputs go to the chat, not git.

## 1. Read-only audit (changes nothing)

```
cd /opt/amw-studio 2>/dev/null && echo "install folder found" ; docker compose ls -a
docker ps -a --format '{{.Names}}\t{{.Image}}\t{{.Status}}'
docker images --format '{{.Repository}}:{{.Tag}}\t{{.Size}}'; docker network ls; docker volume ls
sudo du -sh /opt/amw-studio /opt/amw-studio/data 2>/dev/null
sudo crontab -l 2>/dev/null | grep -i amw; ls /etc/cron.d; systemctl list-units --type=service --no-pager | grep -i -E "amw|studio"
sudo grep -ril "amw-studio" /etc/nginx 2>/dev/null; echo "(no output above = no cron/systemd/nginx for Media Factory)"
free -m; df -h /; nproc; docker stats --no-stream
```

## 2. Export (stops only the Media Factory app for a minute; `docker compose start studio` undoes it)

Wait until no job is running on the dashboard, then:
```
cd /opt/amw-studio && docker compose stop studio && sudo tar czf /root/amw-studio-data.tar.gz data && sha256sum /root/amw-studio-data.tar.gz > /root/amw-studio-data.tar.gz.sha256 && ls -lh /root/amw-studio-data.tar.gz* && docker compose start studio
```
On the laptop (PowerShell; `VPS` = your server address):
```
scp root@VPS:/root/amw-studio-data.tar.gz* $HOME\Downloads\
```

## 3. Removal scope (after the gate)

| Resource | Command |
|---|---|
| Media Factory containers + its compose network | `cd /opt/amw-studio && docker compose --profile quick --profile named down` |
| Media Factory app image | `docker image rm amw-studio-studio` (name as shown by `docker images`) |
| Tunnel image | `docker ps -a --filter ancestor=cloudflare/cloudflared:2026.10.7` → remove the image only if this lists nothing: `docker image rm cloudflare/cloudflared:2026.10.7` |
| Install folder (code, `.env`, data) | `sudo mv /opt/amw-studio /root/amw-studio.removed` → after 7 days and a second check of the laptop: `sudo rm -rf /root/amw-studio.removed /root/amw-studio-data.tar.gz*` |
| Cloudflare tunnel + DNS route of the dashboard | Cloudflare dashboard (owner): Zero Trust → Networks → Tunnels → delete the studio tunnel; DNS → delete its record. The trading domain is not touched. |
| Cron / systemd / nginx / ports | none expected (confirm with §1); the app published only on host loopback |

## 4. After removal

Run §1 again plus the health checks of the other apps → `VPS_RESOURCE_REPORT.md`.
