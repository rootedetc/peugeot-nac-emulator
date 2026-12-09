#!/usr/bin/env python3
"""Generate the static traversal inventory from the read-only W4 UI extraction."""
import argparse
import collections
import json
import re
from pathlib import Path

from nac_tile_router import whd_center

UI = Path('firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui')
MANIFEST = Path('tools/screen_tour_manifest.json')
ROOTS = {
    'media': ('MEDIA_0001', 'Media player', 'sltOpenMediaScreen()'),
    'phone': ('PHONE_0004', 'Phone', 'sltShowPhoneScreen(int32)'),
    'settings': ('SETTINGS_0003', 'User profiles', 'sltRequestShowSettingsPrimaryPanel()'),
    'drive': ('DRIVE_0001', 'Driving functions', 'sltShowDriveScreen(int32)'),
    'apps': ('INTERNET_0005', 'Connected applications', 'LUC sgnShowMainScreen'),
    'nav': ('NAVIGATION_0001', 'Navigation', 'LUC sgnShowMainScreen'),
}
DATA = {
    'media': 'Media library/source model, RCT persistence and playback service',
    'phone': 'Bluetooth HFC, paired handset, telephony and contacts',
    'settings': 'Settings persistence, vehicle configuration and DateTimeService',
    'drive': 'Vehicle configuration, CAN/sensor state and drive mode',
    'apps': 'InternetDataService, connectivity/Wi-Fi and application content',
    'nav': 'GenKit navigationcore, GPS and owner-supplied NDS map dataset',
    'climate': 'Climate/vehicle configuration and CAN HVAC sensor state',
    'hmi': 'UIFwk screen manager, NSM lifecycle and status-group providers',
    'popup': 'HMISystemPopups, screen manager and owning service event',
    'radio': 'Radio tuner and station models',
    'audio': 'AudioManager, source list and playback sink',
    'other': 'Owning application and platform configuration',
}


# Coordinates are relative to the named layout parent unless a fixed sidebar
# rectangle can be composed all the way to WHD space.
CLICK_GEOMETRY = {
    'MEDIA_0001SkinLogic.qml': (
        'contentArea fills its UiKit slot',
        ['dpiPx(330)', 'dpiPx(300)', 'dpiPx(190)', 'IconLabelButton implicit height'],
        'UiKit content slot origin, DPI and implicit height; playByModeAvailable and showTrackSlider',
    ),
    'MEDIA_0001SkinLogicDS.qml': (
        'contentArea fills its UiKit slot',
        ['(parent.width - width) / 2', 'primarySecondaryInfoLoader.bottom',
         'dpiPx(190)', 'IconLabelButton implicit height'],
        'UiKit content slot, loader geometry, DPI and implicit height; playByModeAvailable',
    ),
    'SETTINGS_0003SkinLogic.qml': (
        'groupSubSettings Column at content slot left and vertically centered',
        ['0', '0', 'dpiPx(262)', 'dpiPx(70)'],
        'UiKit content slot geometry and DPI; hasMultipleAmbiances changes column height',
    ),
    'SETTINGS_0003SkinLogicDS.qml': (
        'groupSubSettings Column inset by Style.ambiance.global_margin_4 and vertically centered',
        ['0', '0', 'dpiPx(262)', 'dpiPx(68)'],
        'UiKit slot geometry, style margin and DPI; hasMultipleAmbiances changes column height',
    ),
    'SETTINGS_0006SkinLogic.qml': (
        'SmartGrid in SecondaryScreen, three items in upper row',
        ['SmartGrid cell x', 'SmartGrid cell y', 'TwoToneButton layout width',
         'TwoToneButton layout height'],
        'UiKit grid layout and visibility of preceding controls; getCombinePersoAvailable',
    ),
    'RADIO_0007SkinLogic.qml': (
        'First ColumnScreen leftButtons item, leftButtonAreaWidth = dpiPx(170)',
        ['leftButtons layout x', 'leftButtons layout y', 'parent.width',
         'IconLabelButton implicit height'],
        'UiKit left-button layout and DPI; Radio has no tile stream',
    ),
    'LWHDScreenUILogicZ5.qml': (
        '320 px left sidebar, Column spacing 0; previous Row height 86',
        ['-100', '0', '420', '114'],
        'Fixed visible WHD rectangle; sidebar input and popup capture require a driver',
    ),
    'ScreenUILogicZ5.qml': (
        'SD status-row layout',
        ['row layout x', 'row layout y', 'implicitWidth dpiPx(80)', 'implicitHeight parent.height'],
        'SD recording lane and visibility of preceding groups; isNotificationButtonVisible',
    ),
}


def click_geometry(parent):
    name = Path(parent).name
    if name not in CLICK_GEOMETRY:
        return {}
    layout, item_rect, remaining = CLICK_GEOMETRY[name]
    geometry = {'parent_layout': layout, 'item_xywh': item_rect, 'remaining': remaining,
                'status': 'unproven'}
    if name == 'LWHDScreenUILogicZ5.qml':
        geometry.update(status='proven', whd_bounds=[0, 86, 320, 114])
    return geometry


def lane(parts):
    app = parts[1]
    if app == 'Conn':
        return 'phone' if parts[2] in {'Phone', 'AddressBook', 'Messaging'} else 'apps'
    if app == 'Vehicle':
        return 'climate' if parts[2] == 'ClimateHMILib' else 'drive'
    return {'Media': 'media', 'Settings': 'settings', 'Nav': 'nav',
            'UIFramework': 'hmi', 'HMISystem': 'popup', 'Radio': 'radio',
            'Audio': 'audio', 'WebBrowser': 'apps'}.get(app, 'other')


def humanize(value):
    value = re.sub(r'^\w+_\d+_(?:Label|Button|Text|Title)_', '', value)
    value = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', value)
    return value.replace('_', ' ').strip().capitalize()


def build(ui, reviewed=None):
    """Regenerate the manifest; keep explicitly reviewed entries.

    Only rows whose entry carries ``status: reviewed_coordinates`` survive the
    static rebuild (they were reviewed offline against shipped QML and
    binaries; see notes/settings-0014-calibration-2026-11-29.md). Every other
    row and field is derived from the UI extraction, so the static pass cannot
    silently keep a stale click.
    """
    kept, kept_rows = {}, {}
    for row in (reviewed or {}).get('screens', {}).values():
        for entry in row.get('entries', ()):
            if entry.get('status') == 'reviewed_coordinates':
                kept[row.get('qml'), entry.get('parent')] = entry
                kept_rows[row.get('qml')] = row
    # Reviewed edges the static pass cannot attribute (the QML calls
    # requestShow(prScreenID_*), a native enum with no QML string): the row
    # itself carries the reviewed edge. `pending` drops every edge the static
    # pass did reproduce below, so only genuinely unattributable ones survive.
    pending = dict(kept)
    files = sorted((ui / 'HMIApplications').rglob('*.qml'))
    all_skins = {p for p in files if 'SkinLogic' in p.name}
    shell_names = {'MenuPopup_GeneralMenuLogic.qml', 'HMI_2114_NotificationPanelLogic.qml',
                   'ScreenUILogicZ5.qml', 'LWHDScreenUILogicZ5.qml',
                   'RWHDScreenUILogicZ5.qml', 'HMI_KeyboardContainer.qml',
                   'KeyboardLanguageScreen.qml', 'HMI_StandByPanel.qml',
                   'ScreenUILogicZWelcome.qml'}
    paths = sorted(all_skins | {p for p in files if p.name in shell_names
                               or p.name.startswith('ONOFF_')
                               or 'HMISystemPopups' in p.parts and p.name.endswith('Logic.qml')})
    rows = {}
    content = {}
    for p in paths:
        key = p.relative_to(ui).as_posix()
        group = lane(p.relative_to(ui).parts)
        qml = p.read_text(encoding='utf-8', errors='replace')
        qml = re.sub(r'/\*.*?\*/', '', qml, flags=re.S)
        content[key] = qml
        title = re.search(r'\btitle\s*:\s*"([^"]+)"', qml)
        context = re.search(r'\bcontext\s*:\s*"([^"]+)"', qml)
        label = title[1] if title else None
        title_text = label or (context[1] if context else re.sub(r'SkinLogic.*|Logic$', '', p.stem))
        apis = sorted(set(re.findall(r'\b([A-Z]\w*Api)\s*\.', qml)))
        rows[key] = {
            'qml': key, 'title': humanize(title_text) or p.stem,
            'title_key': label, 'lane': group, 'skin_logic': p in all_skins,
            'stream': group if group in ROOTS else 'hmi' if group == 'hmi' else None,
            'scope': 'adjacent' if group in {'radio', 'audio', 'other'} else 'tour',
            'parent': None, 'entries': [],
            'data': [DATA[group]], 'qml_apis': apis,
        }

    carousel = next(key for key in rows if key.endswith('/MenuPopup_GeneralMenuLogic.qml'))
    rows[carousel]['title'] = 'Six-tile carousel'
    for key, row in rows.items():
        if key.endswith('/RWHDScreenUILogicZ5.qml'):
            row.update(title='Right WHD status bar', data=[
                'DateTimeService com.contiautomotive.carinfo /com/contiautomotive/carinfo/DateTime',
                'Broker registration of SETTINGS_0001_Group_TimeLogic_WHD.qml',
            ])
        elif key.endswith('/LWHDScreenUILogicZ5.qml'):
            row.update(title='Left WHD status bar', data=[
                'Outside temperature from vehicle sensors',
                'Broker registration of SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml',
            ])
    for group, (stem, title, action) in ROOTS.items():
        key = next(k for k, row in rows.items() if row['lane'] == group
                   and k.endswith(f'/{stem}SkinLogic.qml'))
        rows[key].update(title=title, parent=carousel)
        rows[key]['entries'].append({
            'kind': 'tile', 'parent': carousel, 'status': 'existing_tile_route',
            'target': group, 'xy': list(whd_center(group)), 'action': action,
            'source': 'notes/SIX-TILE-SHOW-PATHS.md',
        })

    # IDs are local to a screen-manager domain. A unique matching hide in the
    # same QML directory is a candidate association, not registration proof.
    hide = collections.defaultdict(set)
    for key, qml in content.items():
        for screen_id in re.findall(r'\brequestHide\(\s*(prScreenID_\w+)\s*\)', qml):
            if key.endswith('SkinLogic.qml'):
                hide[(str(Path(key).parent), screen_id)].add(key)
    by_id = collections.defaultdict(set)
    for key, row in rows.items():
        match = re.search(r'([A-Z]+_\d+)', Path(key).name)
        if match and (key.endswith('SkinLogic.qml') or not row['skin_logic']):
            by_id[row['lane'], match[1]].add(key)
    for key, qml in content.items():
        for click in re.finditer(
            r'\bonClicked\s*:\s*(?:\{[^{}]*?)?(?:\w+\.)?requestShow'
            r'\(\s*([\w.]+)\s*\)', qml
        ):
            screen_id = click[1]
            candidates = hide[str(Path(key).parent), screen_id] - {key}
            nav_id = re.fullmatch(r'HMINavEnum\.SCREEN_ID_(\d+)', screen_id)
            explicit_id = re.search(r'([A-Z]+_\d+)', screen_id)
            if nav_id:
                candidates |= by_id['nav', 'NAVIGATION_' + nav_id[1]] - {key}
            elif explicit_id:
                candidates |= by_id[rows[key]['lane'], explicit_id[1]] - {key}
            controls = list(re.finditer(r'\b(objectName|id)\s*:\s*"?([\w.-]+)', qml[:click.start()]))
            if len(candidates) != 1 or not controls:
                continue
            control = controls[-1]
            child = next(iter(candidates))
            entry = {
                'kind': 'click', 'parent': key,
                'status': 'unproven',
                'target': 'notificationButton' if screen_id == 'HMI_2114' else control[2],
                'target_type': 'qml_id' if screen_id == 'HMI_2114' else 'qml_' + control[1],
                'xy': None, 'action': f'requestShow({screen_id})', 'source': key,
                'geometry': click_geometry(key),
            }
            reviewed_entry = kept.get((child, key))
            if reviewed_entry is not None:
                # Offline review wins over the static default: keep every
                # reviewed field verbatim (xy, item_bounds, attempts, source).
                entry.update(reviewed_entry)
                pending.pop((child, key), None)
            rows[child]['entries'].append(entry)
    for parent, qml in content.items():
        for filename in sorted(set(re.findall(r'\bsource\s*:\s*"([^"/]+\.qml)"', qml))):
            child = (Path(parent).parent / filename).as_posix()
            if child in rows and child != parent:
                rows[child]['entries'].append({
                    'kind': 'loader', 'parent': parent, 'status': 'unproven',
                    'target': filename, 'xy': None, 'action': 'QML Loader source',
                    'source': parent,
                })

    for key, row in rows.items():
        name = Path(key).name
        if name != 'MenuPopup_GeneralMenuLogic.qml' and (
                '/StatusBar/' in key or name.startswith('ONOFF_')
                or 'HMISystemPopups' in key or '/NotificationList/' in key
                or '/Keyboard/' in key):
            row['entries'].append({
                'kind': 'service', 'parent': None, 'status': 'unproven',
                'target': None, 'xy': None,
                'action': ('Status group registration and visibility' if '/StatusBar/' in key
                           else 'Owning app or system event'),
                'source': 'notes/fidelity-2026-11-28.md',
            })
        if row['parent'] is None:
            parents = {entry['parent'] for entry in row['entries']}
            if len(parents) == 1:
                row['parent'] = parents.pop()
        if not row['entries']:
            row['entries'].append({
                'kind': 'startup' if key == carousel else 'unresolved',
                'parent': None, 'status': 'unproven', 'target': None, 'xy': None,
                'action': 'Wait for carousel' if key == carousel else None,
                'source': key,
            })

    # A reviewed edge the static pass could not attribute stays the row's
    # committed route. The row may only carry non-navigable filler entries at
    # this point (unresolved/startup/service); anything the static pass really
    # resolved is left alone.
    for (key, parent) in pending:
        row = rows.get(key)
        if row is None or any(e.get('kind') not in ('unresolved', 'startup', 'service')
                              for e in row['entries']):
            continue
        row['parent'] = parent
        row['entries'] = [e for e in kept_rows[key].get('entries', ())
                          if e.get('status') == 'reviewed_coordinates'
                          and e.get('parent') == parent]
    return {'schema_version': 1, 'ui_root': UI.as_posix(),
            'skin_logic_total': len(all_skins), 'screens': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ui', type=Path, default=UI)
    parser.add_argument('--out', type=Path, default=MANIFEST)
    args = parser.parse_args()
    if not (args.ui / 'HMIApplications').is_dir():
        parser.error('missing HMIApplications in the UI extraction')
    current = None
    if args.out.is_file():
        try:
            current = json.loads(args.out.read_text())
        except ValueError:
            current = None
    args.out.write_text(json.dumps(build(args.ui, reviewed=current), indent=2) + '\n')


if __name__ == '__main__':
    main()
