# VPS resource report

Status: **"before" measured by the owner on 2026-12-02 (read-only audit, screenshots in chat); "after" pending.**

| Measure | Before removal | After removal |
|---|---|---|
| RAM used / free (`free -m`) | total 7935 MB, used 3600, available 4334; swap 433 of 2047 MB used | — |
| Disk used / free on `/` (`df -h /`) | 96 GB, used 29 GB, free 67 GB (31 %) | — |
| CPU count (`nproc`) | 2 | — |
| Media Factory folder size | 2.1 GB | removed |
| Media Factory containers / images | 2 containers (app 44.8 MiB RAM, tunnel 28.3 MiB, both idle); images: app 2.7 GB, cloudflared 98.6 MB (used only by the Media Factory tunnel); network: its compose default network | none |
| AMW Trading health | all its containers up, health checks healthy | REQUIRES OWNER OUTPUT |
| BagMitra health | compose project listed; containers to confirm in the after-check | REQUIRES OWNER OUTPUT |
| Ports free for Digital Marketplace | — | from `ss -ltn` after removal |

Server details (addresses, ports, container names of other apps) are kept out of this public file: record them in
the owner's private notes.

## Findings of the audit

- Media Factory owns only: 2 containers, 2 images, 1 network, the install folder. No named volume (the app uses a
  bind mount; the Dockerfile declares no VOLUME, so the two anonymous volumes listed belong to other software and
  stay). No cron entry, systemd unit or nginx file for Media Factory (the cron.d files listed are system/other).
- **Expected gain from removal: about 4.9 GB disk** (2.7 + 0.1 GB images + 2.1 GB folder) **but only about 75 MB
  RAM**, because the studio is idle most of the time. The RAM headroom for Digital Marketplace is mainly the
  4.3 GB already available.
- Owner attention (not part of this task, nothing touched): one trading-app container runs at about 92 % of its own
  memory limit, and older trading-app image versions occupy several GB of disk.
