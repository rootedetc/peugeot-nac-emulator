# ACTIVE GOALS — cloud takeover

Update this file every 30–60 minute cycle. Status values: TODO / ACTIVE / PASS /
BLOCKED. A PASS needs markers + stream + PNG + HOME.

| # | Goal | Owner | Status | Next action / evidence |
|---|---|---|---|---|
| G1 | Full OS emulation, all six tiles + clock/temp | lead | ACTIVE | 4/6 tiles PASS; HmiAfwk is the linchpin |
| G1a | Media tile | W1 | PASS | `evidence/verify-media-hooks`, 10,712 px |
| G1b | Phone tile | W1 | PASS | `evidence/final-phone`, 11,904 px |
| G1c | Settings tile | W1 | PASS | `evidence/guard-settings`, 33,786 px |
| G1d | Drive tile | W1 | PASS | `evidence/guard-drive`, 22,428 px |
| G1e | Internet/Apps tile | W4 | BLOCKED | master owner=1, WiFi mock ready, app registers 0 shm slots → HmiAfwk |
| G1f | Navigation tile | W4 | BLOCKED | same; map placeholder staged, GPS mock pending |
| G1g | Status-line clock/temp | W5 | BLOCKED | SHM group 0/1 writes, QML text empty; force helper boot PARTIAL |
| G1h | Stock-systemd entire OS | W5 | PARTIAL PASS | 0 failed units, carousel + sidebars/art; clock text missing |
| G2 | Payload/exploit lane + native UI | lead | PASS/PARTIAL | FOM popup PASS (`evidence/r28`); manager planned |
| G3 | Hardware entry point | lead | TODO | Pi Zero 2 W plan; needs bench |
| G4 | Widescreen CarPlay | lead | BLOCKED | needs iPhone + car/bench |
| G5 | Wireless CarPlay | lead | BLOCKED | needs phone/BT/WLAN/car |
| G6 | Hidden/debug inventory | lead | ACTIVE | FOM/diagnosis inventory started |

Next: HmiAfwk/master provider → Apps/Nav + statusline; run six-tile acceptance;
then commit/update this board.
