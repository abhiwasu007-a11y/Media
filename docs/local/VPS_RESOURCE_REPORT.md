# VPS resource report

Status: **pending owner measurements.** No values are assumed here.

| Measure | Before removal | After removal |
|---|---|---|
| RAM used / free (`free -m`) | REQUIRES OWNER OUTPUT | — |
| Disk used / free on `/` (`df -h /`) | REQUIRES OWNER OUTPUT | — |
| CPU count / load (`nproc`, `uptime`) | REQUIRES OWNER OUTPUT | — |
| Media Factory folder size | REQUIRES OWNER OUTPUT | removed |
| Media Factory containers / images | REQUIRES OWNER OUTPUT | none |
| AMW Trading health | REQUIRES OWNER OUTPUT | REQUIRES OWNER OUTPUT |
| BagMitra health | REQUIRES OWNER OUTPUT | REQUIRES OWNER OUTPUT |
| Ports free for Digital Marketplace | — | from `ss -ltn` after removal |

Server details (addresses, ports, container names of other apps) are kept out of this public file: record them in
the owner's private notes.
