#!/usr/bin/env python3
"""Offline screen audit: app/route/service/blocker per shipped screen.

Reads the static tour manifest (`tools/screen_tour_manifest.json`, produced by
`tools/build_screen_tour.py`) and the extracted QML tree, and derives one audit
row per manifest screen:

* the shipped **app** that owns the QML (directory-based, never guessed),
* the **route** class: how the screen can be reached from the running lane,
* the **gap class**: what is missing before it can be shown at all,
* the **service** family the screen reads its data from,
* the **blocker**: the single first blocking dependency, in order.

Nothing here boots a guest and nothing here is screen evidence. It is an
inventory: every fact points at a file, a manifest row or a note section.

Outputs (both committed):
* `tools/screen_audit.json`  — the machine-readable audit (schema 1),
* `notes/screen-audit-2026-11-29.md` — the human gap report.

Usage:
  python3 tools/screen_audit.py            # rewrite JSON + markdown, print summary
  python3 tools/screen_audit.py --check    # fail if the committed files are stale
  python3 tools/screen_audit.py --json     # print the audit JSON only
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
MANIFEST = TOOLS / 'screen_tour_manifest.json'
AUDIT = TOOLS / 'screen_audit.json'
REPORT = ROOT / 'notes' / 'screen-audit-2026-11-29.md'
UI = ROOT / 'firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui'
SCHEMA = 1

# QML app root -> shipped app and its stream owner (nac_tile_router.PORTS).
# `None` means no tile stream: the QML is loaded by another process.
APPS = {
    'AAuto': ('AAuto (Android Auto)', None),
    'Audio': ('AudioApp', None),
    'CarPlay': ('CarPlayApplication', None),
    'Conn/Phone': ('PhoneApplication', 'phone'),
    'Conn/AddressBook': ('PhoneApplication', 'phone'),
    'Conn/Messaging': ('PhoneApplication', 'phone'),
    'Mirror': ('MirrorLinkApplication', None),
    'Speech': ('SpeechApplication', None),
    'WebBrowser': ('WebBrowserApplication', None),
    'Conn/Internet': ('InternetApplication', 'apps'),
    # Platform services loaded inside the owning app process; no own stream.
    'Conn/Connectivity': ('InternetApplication (Connectivity plugin)', 'apps'),
    'Conn/OnstarBoxManager': ('InternetApplication (Onstar plugin)', 'apps'),
    'Conn/ATBManager': ('InternetApplication (ATB plugin)', 'apps'),
    'Conn/ConnectionManager': ('InternetApplication (ConnectionManager plugin)', 'apps'),
    'Conn/USBManager': ('InternetApplication (USBManager plugin)', 'apps'),
    'Conn/TMServiceManager': ('InternetApplication (TM service plugin)', 'apps'),
    'HMISystem': ('HMIInternalApplication (system popups)', 'hmi'),
    'Media': ('MediaApp', 'media'),
    'Nav': ('NavigationApp', 'nav'),
    'Radio': ('RadioApp', None),
    'Sem': ('SemApplication', None),
    'Settings': ('SettingsApp', 'settings'),
    'Swl': ('SwlUpdater', None),
    'UIFramework': ('HMIInternalApplication', 'hmi'),
    'Vehicle/DriveHMILib': ('DriveApplication', 'drive'),
    'Vehicle/IdvrHMILib': ('DriveApplication', 'drive'),
    'Vehicle/MultiDriveHMILib': ('DriveApplication', 'drive'),
    'Vehicle/HybridHMILib': ('DriveApplication', 'drive'),
    'Vehicle/Multidrive': ('DriveApplication (Multidrive plugin)', 'drive'),
    'Vehicle/ClimateHMILib': ('ClimateApplication', None),
}

# Route classes, best first. A route states what it takes to reach the screen;
# it does not claim the screen was reached (runtime coverage is 0/485).
ROUTE_ORDER = ('tile', 'tile_subpage', 'launcher', 'none')
ROUTES = {
    'tile': 'tile click already routed by nac_tile_router (NACI + shipped app show)',
    'tile_subpage': 'in-app click; manifest edge unproven (needs reviewed coordinates)',
    'launcher': 'QML loaded by an app that has no tile stream (launcher/driver needed)',
    'none': 'no route: no tile, no parent edge, no loadable owner',
}

# Gap classes, in blocker priority order (first = show first).
GAP_ORDER = ('framebuffer', 'service_owner', 'map_dataset', 'subpage_navigation',
             'screen_data')
GAPS = {
    'framebuffer': 'no runtime framebuffer path for this app (no tile stream / no app port)',
    'map_dataset': 'navigation app aborts: GenKit map-match provider unowned + NDS dataset absent',
    'launch_path': 'reserved: app starts but no show edge from the running lane',
    'subpage_navigation': 'parent screen routed; subpage click geometry unproven',
    'screen_data': 'screen reachable; contents empty without data',
    'service_owner': 'never launched in any committed lane',
}

# Service families a screen needs for its *content*.
SERVICES = {
    'media': 'mms / com.contiautomotive.Multimedia + MediaAppLogic PCL keys '
             '(notes/data-providers-2026-11-28.md §A)',
    'phone': 'Bluetooth HFC handset, telephony + Addressbook service',
    'settings': 'PCL settings persistency + DateTimeService '
                '(notes/data-providers-2026-11-28.md §B)',
    'drive': 'vehicle configuration, CAN/sensor state, drive mode',
    'apps': 'InternetDataService, connectivity/Wi-Fi, app content '
            '(notes/data-providers-2026-11-28.md §D)',
    'nav': 'GenKit navigationcore + owner-supplied NDS map dataset',
    'climate': 'vehicle configuration + CAN HVAC sensor state '
               '(notes/data-providers-2026-11-28.md §C)',
    'hmi': 'UIFwk screen manager, NSM lifecycle, status-group providers',
    'popup': 'HMISystemPopups event from the owning service',
    'radio': 'Radio tuner + station models (nac_radio_mock.c exists)',
    'audio': 'AudioManager + playback sink',
    'other': 'owning application and platform configuration',
}

# Ordered blocking dependencies, one line per gap class. `ready` rows have no
# blocker: their first frame is proven, only HOME/data remain unproven.
BLOCKERS = {
    'framebuffer': 'no stream port for the owning process; add an app port to '
                   'nac_tile_router.PORTS/nac-tile-apps.sh and a launcher',
    'map_dataset': 'own com.ovip.NavigationApplicationService.INavigation and '
                   'org.genivi.navigationcore.MapMatchedPosition before launch, '
                   'then supply an owner NDS dataset (evidence/nav-rct-9)',
    'launch_path': 'get a show edge (carousel tile or SMS screen id) from the '
                   'running lane to this QML',

    'subpage_navigation': 'reviewed click coordinates for the parent control '
                          '(manifest status=reviewed_coordinates + item_bounds)',
    'screen_data': 'data plugin is data-only and allowed; no pixels involved',
    'service_owner': 'no committed lane started this process; first prove it '
                     'starts and owns its bus name',
}

# Committed runtime evidence for the exact QML row, from
# notes/fidelity-2026-11-28.md §B. `open` = real first frame captured but HOME
# unproven; `blocked` = the app dies or never shows. Every other row is
# `not_attempted` -- per-row coverage is 0/485.
RUNTIME = {
    'HMIApplications/Media/qml/MediaHMILib/MEDIA_0001SkinLogic.qml':
        ('open', 'evidence/r25/01-media-open.png'),
    'HMIApplications/Conn/Phone/qml/PhoneHMILib/PHONE_0004SkinLogic.qml':
        ('open', 'evidence/r32/01-phone-open.png'),
    'HMIApplications/Settings/qml/SettingsHMILib/SETTINGS_0003SkinLogic.qml':
        ('open', 'evidence/guard-settings/01-settings-open.png'),
    # Drive is not a routed tile (the carousel tile opens DriveApplication,
    # but the tile lane never sends sltShowDriveScreen(n)), so the only
    # committed Drive frame is the app's own first frame under the HOME
    # witness. The per-screen row stays not_attempted.
    'HMIApplications/Conn/Internet/qml/InternetHMILib/INTERNET_0005SkinLogic.qml':
        ('open', 'evidence/w6-app-lucshow-6/01-apps-open.png'),
    'HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/'
    'qml/Carousel/MenuPopup_GeneralMenuLogic.qml':
        ('open', 'evidence/p0-stock-mac7/frame-1920x720-seq3-seq3.png'),
    'HMIApplications/Nav/qml/NavigationAppHMILib/NAVIGATION_0001SkinLogic.qml':
        ('blocked', 'evidence/nav-rct-9/summary.json'),
}
# Lane-level status kept next to the per-row map so a reader can tell "the
# app opened (root only)" from "the app died" at a glance.
LANE_STATUS = {
    'media': 'open', 'phone': 'open', 'settings': 'open',
    'drive': 'open (app first frame only, show path unproven)',
    'apps': 'open', 'hmi': 'open', 'nav': 'blocked',
}

# Runtime acceptance rows in tools/full_os_witness.py SCREENS (grouped), so a
# lead can see which grouped row a screen family feeds.
MATRIX_ROWS = {
    'media': ('media', 'media_tabs'),
    'phone': ('phone', 'phone_states'),
    'settings': ('settings', 'settings_subpages'),
    'drive': ('drive',),
    'apps': ('apps', 'apps_online'),
    'nav': ('nav', 'nav_map'),
    'climate': ('climate',),
    'hmi': ('carousel', 'statusline', 'shutdown'),
    'popup': ('popup',),
}

# The one bridge tutorial the tour harness can drive tonight: tile -> app
# stream -> NACI -> requestShow. Anything that needs a new process port, a new
# app launcher or a map dataset is 'needs new capability'.
CAPABILITY = {
    'framebuffer': 'new app port + launcher',
    'service_owner': 'new app port + launcher',
    'launch_path': 'new app port + launcher',
    'map_dataset': 'map-match provider + NDS dataset',
    'subpage_navigation': 'reviewed click coordinates',
    'screen_data': 'data provider (real interface)',
}

DATE = '2026-11-29'


# Prefixes are tried longest first so `Vehicle/ClimateHMILib` wins over
# `Vehicle` and `Conn/Internet` over `Conn`.
APP_PREFIXES = sorted(APPS.items(), key=lambda kv: -len(kv[0]))


def app_class(record):
    """App without the plugin qualifier (the plugin variant stays in `app`)."""
    return record.split(' (')[0]


def app_of(parts):
    """Map a UI-relative QML path (parts) to its shipped app record."""
    if len(parts) < 3 or parts[0] != 'HMIApplications':
        return None
    # Try the app root alone and with the library directory, longest first.
    parts2 = Path(*parts[1:]).parts
    joined = [Path(parts[1]).as_posix()]
    if len(parts2) > 1:
        joined.append((Path(parts[1]) / parts2[1]).as_posix())
    for candidate in joined:
        for prefix, record in APP_PREFIXES:
            if candidate == prefix or candidate.startswith(prefix + '/'):
                return record
    return None


def route_of(row):
    if any(e['kind'] == 'tile' for e in row['entries']):
        return 'tile'
    if row['parent'] is not None:
        return 'tile_subpage'
    if row['scope'] == 'adjacent':
        return 'launcher'
    return 'none'


def reviewed_edge(row):
    """True when the row's parent hop carries reviewed click geometry.

    ``subpage_navigation`` is defined as "reviewed click coordinates for the
    parent control (manifest status=reviewed_coordinates + item_bounds)", so a
    row that has exactly that is no longer blocked on coordinates: what remains
    is the runtime witness.
    """
    return any(e.get('status') == 'reviewed_coordinates'
               and e.get('parent') == row.get('parent')
               and e.get('item_bounds') for e in row['entries'])


def gap_of(row, route):
    """First blocking dependency for this screen, by GAP_ORDER.

    Rules, in evaluation order (each row gets exactly one class):

    1. a carousel tile exists -> the app shows tonight; only content/data is
       missing (`map_dataset` for Nav, whose show path aborts, else
       `screen_data`);
    2. the owning process has no stream -> it cannot present a frame at all
       (`framebuffer`): Radio, Audio, Climate, CarPlay, AAuto, Swl, Mirror,
       Speech, Sem, WebBrowser;
    3. Nav without a tile edge -> `map_dataset` (same aborted show path);
    4. a resolved same-app parent (`route == 'tile_subpage'`) ->
       `subpage_navigation` (coordinates);
    5. a `tour` row with no static show edge -> `service_owner`;
    6. otherwise (`launcher`/`none` outside the tour) -> `launch_path`.

    Data is last because data rows are the ones that already open.
    """
    if any(e['kind'] == 'tile' for e in row['entries']):
        return 'map_dataset' if row['lane'] == 'nav' else 'screen_data'
    if row['app_stream'] is None:
        return 'framebuffer'
    if row['lane'] == 'nav':
        return 'map_dataset'
    if route == 'tile_subpage':
        return 'subpage_navigation'
    if route == 'none' and row['scope'] == 'tour':
        return 'service_owner'
    return 'launch_path'


def service_of(row):
    return SERVICES.get(row['lane'], SERVICES['other'])


def runtime_of(row, app_stream):
    """Committed runtime status for this exact QML file (app-stream lanes only)."""
    entry = RUNTIME.get(row['qml'])
    if app_stream is None or not entry:
        return {'status': 'not_attempted', 'screen': None, 'evidence': None}
    status, evidence = entry
    return {'status': status, 'screen': row['qml'], 'evidence': evidence}


def audit_row(key, row):
    parts = Path(key).parts
    app = app_of(parts)
    app_name, app_stream = app if app else (f'unknown ({parts[1]})', None)
    route = route_of(row)
    row = dict(row, app_stream=app_stream)
    gap = gap_of(row, route)
    opened = RUNTIME.get(key, ('not_attempted',))[0] == 'open'
    reviewed = route == 'tile_subpage' and reviewed_edge(row)
    if opened:
        blocker = None
    elif reviewed:
        blocker = ('runtime witness for the reviewed subpage click '
                   '(coordinates committed)')
    else:
        blocker = BLOCKERS[gap]
    return {
        'qml': key,
        'title': row['title'],
        'title_key': row['title_key'],
        'skin_logic': row['skin_logic'],
        'app': app_name,
        'stream': row['stream'],
        'app_stream': app_stream,
        'lane': row['lane'],
        'scope': row['scope'],
        'route': route,
        'route_note': ('in-app click; reviewed coordinates committed (item_bounds)'
                       if reviewed else ROUTES[route]),
        'parent': row['parent'],
        'gap': gap,
        'blocker': blocker,
        'service': service_of(row),
        'services_used': row['data'],
        'qml_apis': row['qml_apis'],
        'matrix_rows': list(MATRIX_ROWS.get(row['lane'], ())),
        'runtime': runtime_of(row, app_stream),
    }


def manifest_key(manifest):
    """Content-derived manifest fingerprint (path + title + parent + entries).

    The JSON indentation of build_screen_tour.py changed once already (it writes
    two-space, the committed file is 2-space canonical), so the fingerprint is
    taken over the parsed content, not the bytes.
    """
    import hashlib
    rows = {k: {f: v for f, v in row.items() if f != 'entries'}
            for k, row in manifest['screens'].items()}
    entries = {k: row['entries'] for k, row in manifest['screens'].items()}
    payload = json.dumps({'skin_logic_total': manifest['skin_logic_total'],
                          'rows': rows, 'entries': entries},
                         sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(payload.encode()).hexdigest()


def build(manifest):
    rows = manifest['screens']
    screens = {key: audit_row(key, row) for key, row in rows.items()}
    counts = {
        'rows': len(screens),
        'skin_logic': sum(r['skin_logic'] for r in screens.values()),
    }
    for field, order in (('app', None), ('route', ROUTE_ORDER), ('gap', GAP_ORDER),
                         ('lane', None), ('scope', None),
                         ('runtime', ('open', 'blocked', 'not_attempted'))):
        if field == 'app':
            counter = collections.Counter(app_class(r['app']) for r in screens.values())
        elif field == 'runtime':
            counter = collections.Counter(r['runtime']['status'] for r in screens.values())
        else:
            counter = collections.Counter(r[field] for r in screens.values())
        if order:
            counts[field] = {k: counter[k] for k in order if counter[k]}
        else:
            counts[field] = dict(sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])))
    tile_root = collections.Counter(
        r['lane'] for r in screens.values() if r['route'] == 'tile')
    counts['tile_roots'] = dict(sorted(tile_root.items()))
    return {
        'schema_version': SCHEMA,
        'date': DATE,
        'source_manifest': MANIFEST.name,
        'source_manifest_sha256': manifest_key(manifest),
        'ui_root': manifest['ui_root'],
        'denominators': counts,
        'gap_classes': GAPS,
        'route_classes': ROUTES,
        'service_families': SERVICES,
        'screens': screens,
    }


def priority_order(audit_rows):
    """Tour order: gap class first, then most screens reachable per boot.

    Stable and deterministic: gap priority, then lane/title/QML path.
    """
    rank = {g: i for i, g in enumerate(GAP_ORDER)}
    return sorted(audit_rows,
                  key=lambda r: (rank[r['gap']], r['lane'], not r['skin_logic'],
                                 r['title'], r['qml']))


def render_report(audit):
    screens = audit['screens']
    rows = list(screens.values())
    den = audit['denominators']
    out = []
    add = out.append
    add('# Screen audit — every shipped screen, its route, service and blocker')
    add('')
    add(f'**Generated** by `python3 tools/screen_audit.py` on {audit["date"]}; '
        f'source `tools/{audit["source_manifest"]}` '
        f'(fingerprint `{audit["source_manifest_sha256"][:16]}`). '
        'Data: `tools/screen_audit.json` (size it with `wc -l`: it must never be '
        'prettified without a size note, 505 rows is large).')
    add('')
    add('**No QEMU was started in this lane and nothing here is screen evidence.** '
        'Every row is a static fact read from the shipped QML tree plus the notes '
        'cited inline. Runtime coverage is **0/485**: no `*SkinLogic*` screen has '
        'a committed per-screen frame, so the tour fails closed.')
    add('')
    add('### What to do next, honestly')
    add('')
    add('Only **6** screens (the carousel tile roots) can be driven by the '
        'current tour harness tonight. Of those, 5 have a committed first '
        'frame and no remaining static blocker except HOME/data; Nav aborts. '
        '**Zero** of the 485 has a per-screen frame. Everything else needs a '
        'new capability first:')
    add('')
    add('| Capability | Unblocks rows |')
    add('|---|---:|')
    caps = collections.Counter(CAPABILITY[r['gap']] for r in rows)
    for cap, count in sorted(caps.items(), key=lambda kv: (-kv[1], kv[0])):
        add(f'| {cap} | {count} |')
    add('')
    add('So the second screen of the tour is not "deeper in Media" -- it is '
        '**the first in-app subpage**, and that needs one reviewed click '
        'rectangle. The largest single block (Nav, 117 rows) is blocked by a '
        'dataset, not by emulator code.')
    add('')
    add('## 0. Denominators')
    add('')
    add(f'| Quantity | Count |\n|---|---:|')
    add(f'| Manifest rows | {den["rows"]} |')
    add(f'| Shipped `*SkinLogic*.qml` | {den["skin_logic"]} |')
    for name, value in den['scope'].items():
        add(f'| Scope `{name}` | {value} |')
    add('')
    add('Gap class (first blocking dependency, priority order):')
    add('')
    add('| # | Gap class | Rows | Meaning |\n|---:|---|---:|---|')
    for i, (gap, count) in enumerate(den['gap'].items()):
        add(f'| {i} | `{gap}` | {count} | {audit["gap_classes"][gap]} |')
    add('')
    add('Route class:')
    add('')
    add('| Route class | Rows | Meaning |\n|---|---:|---|')
    for route, count in den['route'].items():
        add(f'| `{route}` | {count} | {audit["route_classes"][route]} |')
    add('')
    add('Committed runtime status of the exact QML row:')
    add('')
    add('| Status | Rows |\n|---|---:|')
    for status, count in den['runtime'].items():
        add(f'| `{status}` | {count} |')
    add('')
    add('## 1. App coverage')
    add('')
    add('Per-QML app record, plugin variants kept apart '
        '(§1b rolls them up):')
    add('')
    add('| App record | Rows |')
    add('|---|---:|')
    variants = collections.Counter(r['app'] for r in rows)
    for app, count in sorted(variants.items(), key=lambda kv: (-kv[1], kv[0])):
        add(f'| {app} | {count} |')
    add('')
    add('### 1b. App roll-up (stream owner)')
    add('')
    add('| App | Rows |')
    add('|---|---:|')
    for app, count in den['app'].items():
        add(f'| {app} | {count} |')
    add('')
    add('Navigation carries the single largest block and the only app whose '
        'show path aborts (`evidence/nav-rct-9`: `NAC_TILE_APP_DIED tile=nav '
        'bus=com.ovip.NavigationApplicationService.INavigation`); its 117 rows '
        'all sit behind `map_dataset`.')
    add('')
    add('## 2. Tour plan (priority order)')
    add('')
    add('The tour runs one route per boot. `tile` rows are reachable **now** with '
        'the current apps (the click is already routed by `nac_tile_router`, and '
        '`NAC_HOME_HKS=1` HOME is one filter stage from closing — see '
        '`notes/FLEET-BRIEF-2026-11-29.md`). The `screen_data` rows need data, '
        'not navigation. Everything below is unreachable until its blocker '
        'clears.')
    add('')
    add('### P0 — tile roots reachable now (6)')
    add('')
    add('| Screen | App | Route | Index | Evidence today |')
    add('|---|---|---|---|---|')
    for r in priority_order([r for r in rows if r['route'] == 'tile']):
        rt = r['runtime']
        ev = f'{rt["status"]} — `{rt["evidence"]}`' if rt['evidence'] else rt['status']
        add(f'| `{Path(r["qml"]).name}` | {r["app"]} | tile | {r["lane"]} | {ev} |')
    add('')
    add('### P1 — subpages behind a routed tile (geometry needed)')
    add('')
    subs = [r for r in priority_order(rows) if r['gap'] == 'subpage_navigation']
    add(f'{len(subs)} row(s) have a resolved same-app parent but no reviewed '
        'click. Each is cheap once its parent route is proven (one reviewed '
        'rectangle).')
    add('')
    add('| Screen | Parent | Needed |\n|---|---|---|')
    for r in subs:
        parent = r['parent'].split('/HMIApplications/')[-1] if r['parent'] else '-'
        add(f'| `{Path(r["qml"]).name}` | `{parent}` | reviewed WHD xy + '
            '`item_bounds`, then `screen.json` + PPM |')
    add('')
    add(f'**Caveat (honest limit of the static pass):** the manifest only '
        f'records {len(subs)} same-app parent edge(s). The remaining '
        f'{len([r for r in rows if r["gap"] == "service_owner"])} non-root '
        'rows have *no* static show edge at all -- their navigation is either '
        'native C++ (`requestShow` with a computed id), variant selection, or '
        'a dynamic model. Those are not "no parent"; they are "edge not '
        'resolvable from QML". A runtime `NAC_RT_HMI_TRACE` capture per app '
        'is what turns them into edges; nothing here invents one.')
    add('')
    add('### P2 — data-dependent rows (reachable, contents empty)')
    add('')
    data_rows = [r for r in rows if r['gap'] == 'screen_data']
    add(f'{len(data_rows)} rows. Service family per lane:')
    add('')
    add('| Lane | Rows | Service |\n|---|---:|---|')
    lanes = collections.Counter(r['lane'] for r in data_rows)
    for lane, count in sorted(lanes.items(), key=lambda kv: (-kv[1], kv[0])):
        add(f'| `{lane}` | {count} | {SERVICES[lane]} |')
    add('')
    add('### P3 — no framebuffer path (need an app port + launcher)')
    add('')
    fb = collections.Counter(r['app'] for r in rows if r['gap'] == 'framebuffer')
    add('| App | Rows | First step |\n|---|---:|---|')
    first_step = {
        'ClimateApplication': 'port exists in nac-tile-apps.sh (5562); the '
        'launcher now waits on the owned `com.ovip.hmi.ClimateService`, but no '
        'kept run has printed the ownership answer (runs 5/6, run8 no-claim)',
        'RadioApp': '`nac_radio_mock.c` exists; add a 55xx port + launcher',
        'AudioApp': 'AudioManager + null PulseAudio sink; add port + launcher',
        'CarPlayApplication': '`com.ovip.carplay.CarPlayQtService` owner=0 '
        '(`evidence/carplay-stock-mac1/NOTES.md`); geometry unproven',
        'AAuto (Android Auto)': 'research path only (`stage_aa_candidate.py`)',
        'SwlUpdater': 'out of the current 1:1 matrix (update UI)',
        'MirrorLinkApplication': 'out of scope until the six tiles are green',
        'SpeechApplication': 'out of scope until the six tiles are green',
        'SemApplication': 'out of scope until the six tiles are green',
        'WebBrowserApplication': 'needs a browser + connectivity provider',
    }
    for app, count in sorted(fb.items(), key=lambda kv: (-kv[1], kv[0])):
        add(f'| {app} | {count} | {first_step.get(app, "port + launcher")} |')
    add('')
    add('### P4 — never-launched services and edges not statically resolvable')
    add('')
    so = collections.Counter(r['app'] for r in rows if r['gap'] == 'service_owner')
    add('| App | Rows | Why not yet |\n|---|---:|---|')
    why = {
        'DriveApplication': 'tile lane never sends `sltShowDriveScreen(n)`; '
                            'only the app first frame is committed',
        'PhoneApplication': 'tile lane never sends `sltShowPhoneScreen(n)`; '
                            'root frame only',
        'MediaApp': 'tile lane never sends `sltRequestShowZoneMedia(n,n)`; '
                    'root frame only',
        'SettingsApp': 'root panel only; subpage edges are native',
        'HMIInternalApplication': 'service-driven (status line, NSM, keyboard)',
    }
    for app, count in sorted(so.items(), key=lambda kv: (-kv[1], kv[0])):
        label = app.split(' (')[0]
        add(f'| {app} | {count} | {why.get(label, "edge not resolvable from QML; needs a runtime HMI trace")} |')
    add('')
    add('## 3. Gap list — the blocker per screen')
    add('')
    add('The full per-screen list is `tools/screen_audit.json` (field `blocker`). '
        'The compact form below is one line per distinct blocker, with the rows '
        'it unblocks:')
    add('')
    grouped = collections.defaultdict(list)
    for r in rows:
        if r['blocker']:
            grouped[(r['gap'], r['blocker'])].append(Path(r['qml']).name)
    add('| Gap | Rows | Blocker | Examples |\n|---|---:|---|---|')
    for (gap, blocker), names in sorted(
            grouped.items(), key=lambda kv: (GAP_ORDER.index(kv[0][0]), -len(kv[1]),
                                             kv[0][1])):
        examples = ', '.join(f'`{n}`' for n in names[:3])
        more = f' +{len(names) - 3}' if len(names) > 3 else ''
        add(f'| `{gap}` | {len(names)} | {blocker} | {examples}{more} |')
    add('')
    ready = [Path(r['qml']).name for r in rows if not r['blocker']]
    add(f'Rows with **no** static blocker (first frame already committed, HOME '
        f'and data still unproven): {", ".join(f"`{n}`" for n in ready) or "none"}. '
        'They stay `no-claim` until `six_tile_witness.py` reports '
        '`home_proof=guest-hmi-carousel-show`.')
    add('')
    add('## 4. Runtime matrix mapping')
    add('')
    add('Each screen also names the grouped `tools/full_os_witness.py` row it '
        'feeds, so a grouped PASS can be traced to its members:')
    add('')
    add('| Matrix row | Rows |\n|---|---:|')
    matrix = collections.Counter(m for r in rows for m in r['matrix_rows'])
    for name, count in sorted(matrix.items(), key=lambda kv: (-kv[1], kv[0])):
        add(f'| `{name}` | {count} |')
    add('')
    add('Lanes with no matrix row are listed in the JSON with `matrix_rows: []`; '
        'they are outside the current 1:1 matrix by design.')
    add('')
    add('## 5. Running this tour in a multi-slot window')
    add('')
    add('The owner allows up to three concurrent QEMUs (2026-11-29). The tour '
        'harness picks its ports from the slot the gate assigns, through '
        '`tools/qemu_slots.py`, so a slot-2/3 run cannot collide with slot 1:')
    add('')
    add('| Slot | HMI | Tile apps | Window |')
    add('|---:|---:|---|---|')
    for s in (1, 2, 3):
        p = [5555 + 100 * (s - 1) + i for i in range(7)]
        add(f'| {s} | {p[0]} | {p[1]}..{p[-1]} | +{100 * (s - 1)} |')
    add('')
    add('Every lane resolves its ports through `tools/qemu_slots.py`: '
        '`six_tile_witness.py`, `climate_witness.py`, `instant_boot.py`, '
        '`w1_app_lab.py` and `run-real.sh`. Precedence is uniform -- an '
        'explicit argument (`SIX_PORTS`, `CLIMATE_HMI_PORT`/`CLIMATE_PORT`, '
        '`IB_PORTS`, `W1_PORT`/`W1_PORTS`, `NAC_RT_STREAM_PARK_PORT`) wins, '
        'then `NAC_QEMU_SLOT`, then `NAC_QEMU_SLOT_PREF`, then the historic '
        '5555 base. `emulator-rt/guest/nac-tile-apps.sh` derives its dial '
        'ports from `NAC_TILE_PORT_BASE`, so the guest and host agree. Use '
        '`NAC_RT_SMP=1` while three guests share the host.')
    add('')
    add('**Probe port:** the instant-boot park/release probe sits at `base+50` '
        '(5605/5705/5805), inside the lane\'s own window. A `+100` offset would '
        'land exactly on the next slot\'s HMI port, which is why `qemu_rt3.'
        'PARK_PROBE_OFFSET` and `qemu_slots.PARK_PROBE_OFFSET` are both 50 and a '
        'test keeps them equal.')
    add('')
    add('```sh')
    add('# one route, slot pinned by the gate (the gate exports NAC_QEMU_SLOT)')
    add('NAC_QEMU_SLOTS=3 sh tools/qemu_gate.sh env SIX_TILES=media \\')
    add('  SIX_EVIDENCE=evidence/screen-tour-media-slot<slot> \\')
    add('  PYTHONDONTWRITEBYTECODE=1 NAC_RT_SMP=1 \\')
    add('  python3 -u tools/screen_tour_witness.py --run \\')
    add('  --screen MEDIA_0001SkinLogic.qml --evidence evidence/screen-tour-media-slot<slot>')
    add('```')
    add('')
    add('## 6. Static verification')
    add('')
    add('```sh')
    add('python3 tools/screen_audit.py --check                  # audit/JSON in sync')
    add('python3 -m unittest tests.test_screen_audit -v         # manifest + order pin')
    add('python3 -m unittest tests.test_qemu_slots -v           # per-slot ports')
    add('python3 -m unittest discover -s tools -p test_screen_tour.py   # tour manifest')
    add('```')
    add('')
    add('`vehicle_tested=false`, `installable=false`, QEMU untouched.')
    return '\n'.join(out) + '\n'


def dump_json(audit):
    """Canonical audit bytes: one screen per line keeps the diff readable."""
    head = json.dumps({k: v for k, v in audit.items() if k != 'screens'}, indent=1)
    rows = audit['screens']

    def row(key):
        return (f'  {json.dumps(key)}: '
                f'{json.dumps(rows[key], separators=(", ", ": "))}')

    body = ',\n'.join(row(key) for key in rows)
    return head[:-2] + ',\n "screens": {\n' + body + '\n }\n}\n'


def load_manifest(path=MANIFEST):
    return json.loads(path.read_text())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=MANIFEST)
    parser.add_argument('--out', type=Path, default=AUDIT)
    parser.add_argument('--report', type=Path, default=REPORT)
    parser.add_argument('--check', action='store_true',
                        help='exit 1 if the committed outputs are stale')
    parser.add_argument('--json', action='store_true', help='print the audit JSON')
    args = parser.parse_args(argv)
    audit = build(load_manifest(args.manifest))
    payload = dump_json(audit)
    report = render_report(audit)
    if args.json:
        sys.stdout.write(payload)
        return 0
    if args.check:
        stale = [str(p) for p, text in ((args.out, payload), (args.report, report))
                 if not p.is_file() or p.read_text() != text]
        if stale:
            print('stale audit output(s): ' + ', '.join(stale), file=sys.stderr)
            return 1
        print(f'audit in sync: {len(audit["screens"])} rows')
        return 0
    args.out.write_text(payload)
    args.report.write_text(report)
    den = audit['denominators']
    print(f'{den["rows"]} rows, {den["skin_logic"]} SkinLogic, '
          f'gaps={den["gap"]}, routes={den["route"]}, runtime={den["runtime"]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
