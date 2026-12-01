# Rollback guide

| Situation | Action |
|---|---|
| Laptop install fails before VPS removal | Nothing to roll back: the VPS app is untouched (export only stopped it for a minute; `cd /opt/amw-studio && docker compose start studio`). |
| After `docker compose down`, within 7 days | `sudo mv /root/amw-studio.removed /opt/amw-studio && cd /opt/amw-studio && docker compose up -d --build` (named tunnel: `COMPOSE_PROFILES=named`). |
| After the folder was deleted | Re-deploy with the one-line deploy (`apps/studio/deploy.sh`), stop it, replace `data/` with the archive (`sudo tar xzf amw-studio-data.tar.gz -C /opt/amw-studio`), start it. |
| Laptop data damaged | STOP, RESTORE_MEDIA_FACTORY.bat with the newest backup zip (checksums verified), START. |
| Bad update on the laptop | In the app folder: `git log --oneline -5`, `git checkout <previous hash>`, then SETUP_WINDOWS.bat. |
