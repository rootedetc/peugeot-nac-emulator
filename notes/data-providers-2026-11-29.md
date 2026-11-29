# Data providers 2026-11-29 — Media / Settings through the stock service path

**Lane:** `zeron/fleet-data` (fleet agent, 2026-11-29 evening push) ·
**Scope:** data only. No QML/firmware edits, no host drawing, no invented
interface signatures. `vehicle_tested=false`, `installable=false`.
**Supersedes nothing:** `notes/data-providers-2026-11-28.md` remains the PCL /
telecoding record; this note only adds the *provider* layer it left open.

Everything below is read-only from the pinned W4 rootfs
(`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`) unless a section
says "runtime".

---

## 0. Bottom line (what changes for the acceptance test)

The task asked for "a mock data provider that feeds the real service interface,
then open the tile". Static reading shows the Media and Settings tiles are
**not** fed by `MediaDataServiceInterface` / `SettingsDataServiceInterface`.
Those two are thin QSF *proxies* that forward the app's own screens to the
inter-app HMI bus. Feeding them cannot populate either screen:

| interface (the XML the task names) | plugin file | what it is | who owns the D-Bus name |
|---|---|---|---|
| `continental.services.MediaDataServiceInterface` v1.1 | `libMediaHMIServicePlugin.so` | in-process QSF proxy for the app's *own* `MediaHMI` object | **MediaApp itself** (`com.ovip.interHMI.Communication.MediaHMI`) |
| `continental.services.SettingsDataServiceInterface` v1.1 | `libSettingsHMIServicePlugin.so` | same pattern for the app's own `SettingsHMI` object | **SettingsApp itself** (`com.ovip.interHMI.Communication.SettingsHMI`) |

Both `*DataService.xml` files carry `busname` = the app's own inter-HMI name,
and both shipped adaptors (`libMediaHMIServiceAdaptor.so`,
`libSettingsHMIServiceAdaptor.so`) export that exact interface on that exact
path. So the "DataService" of each app is its own UI-side proxy, not a content
feed. The real feed is one layer down:

| screen | what the list/panel actually reads | real provider | shipped XML |
|---|---|---|---|
| Media | `IMediaServices` (QSF) → sources, root lists, metadata | `/usr/bin/mms` = `com.contiautomotive.Multimedia` | `AppFwk/Media/MediaAppFrameworkService.xml` (`implements=IMediaServices`, `busname=com.contiautomotive.Multimedia`) |
| Settings | `SettingsApi` QML plugin → `com.basyskom.SettingsApiInterface/1.0` | (profile block) `com.ovip.afw.ProfileManagement` | `AppFwk/Core/ProfileManagementService.xml` |

The provider targets this lane builds are therefore:

1. **`com.contiautomotive.Multimedia`** — the Media content provider MMS name
   (`nac_mms_mock.c`), reached by the shipped app through
   `MediaAppFrameworkService` → `Mms*Itf` proxies on `systemBus`,
   `/com/contiautomotive/Multimedia`, ifaces `.Manager .File .Playback
   .Bookmark .Capture`.
2. **`com.ovip.afw.ProfileManagement`** — already covered by the existing
   `libNacProfileMock.so`; Settings' profile name comes from there, not from a
   new owner.

---

## A. Media — pinned contract

### A.1 Static pins (this pass)

| item | value | source |
|---|---|---|
| QSF service doc | name `MediaDataService`, file `libMediaHMIServicePlugin.so`, iface `continental.services.MediaDataServiceInterface` 1.1, `bustype=dbus_system`, `busname=com.ovip.interHMI.Communication.MediaHMI` | `AppFwk/Media/MediaDataService.xml:14–27` |
| QSF proxy target | `com.continental.services.MediaDataService` (bus **name** the plugin registers as a QSF service), path `/com/ovip/interHMI/Communication/MediaHMI` | `libMediaHMIServicePlugin.so` strings |
| **content** service | name `MediaAppFrameworkService`, file `libAfwMediaAppFrameworkService.so`, iface `com.ovip.afw.MediaAppFramework.Service`, `implements=IMediaServices`, `busname=com.contiautomotive.Multimedia` | `AppFwk/Media/MediaAppFrameworkService.xml` |
| MMS D-Bus surface used by that lib | bus `com.contiautomotive.Multimedia`; path `/com/contiautomotive/Multimedia`; ifaces `.Manager .File .Playback .Bookmark .Capture`; connection `QDBusConnection::systemBus()` | `libAfwMediaAppFrameworkService.so` (`Mms*Itf` ctors, `systemBus`) |
| MediaApi lower layer | `MediaApiLowerLayerOvip` → `HMIAdaptorV5` → `MultiListAdapter` (list), `IHMIMultiListController` | `libdeclarative_mediaapiplugin.so.1.0.0`, `libMediaHMILib.so.1.0.0` |
| list data source | `CMultiListServer::getSubList`, `sltListAvailable(QString, EListType, bool, ESourceType)`, `sltRootCategoryChanged` | `libMediaAppLogic.so.1.0.0` strings |
| app's own list UI | `MEDIA_0008SkinLogic.qml`: `model: MediaApi.listControllerM0008.model`, `loading: !modelAvailability`; row text from `ListUtils.getMainText(MediaTypes, …)` | `ui/media/.../MEDIA_0008SkinLogic.qml:40–43, 386–497` |
| MMS config | `jukebox_path=/media/datastore_rw/jukebox`, `mms_rw_dir=/var/lib/mms`, `media_engine=cinemo`, `audio_dev_type=pulse` | `/etc/mms.conf` |

The QML is text-complete: with a model and `modelAvailability=true`,
`MEDIA_0008` renders real rows with no host drawing. What is missing is only
the data.

### A.2 The honest fork at MMS

`/usr/bin/mms` links `libcas-mms*` and the **Cinemo media engine**
(`/usr/lib/libme_cinemo.so`, `/usr/lib/cinemo/libNme*.so`) and its config
selects `media_engine=cinemo`, `audio_dev_type=pulse`. Two outcomes are
possible at runtime and the static tree cannot decide between them:

* **(a) MMS indexes the jukebox without an audio device** and answers
  `Plugin.Tracklist` / `.File`; then the stock chain
  `mms → MediaAppFrameworkService → libMediaAppLogic → MediaApi →
  MEDIA_0008` needs **no mock at all** and every pixel is stock.
* **(b) MMS refuses or cannot start** because the Cinemo engine needs
  `/dev/snd` + a PulseAudio server that this lane does not run. Then the
  content side has to come from the provider that stands in at the same D-Bus
  boundary the shipped framework already speaks (`nac_mms_mock.c`).

`nac_mms_mock.c` is therefore written as the **branch-(b) provision**, not as a
replacement for a working MMS: it only ever owns the name when MMS itself did
not (`NAC_MMS_MOCK_NAME_BUSY` is logged and it stops). Running both is
impossible by construction.

### A.3 What `nac_mms_mock.c` does (provider only)

Owned name `com.contiautomotive.Multimedia`, path
`/com/contiautomotive/Multimedia`. It answers the members the shipped
framework calls and logs every call (`NAC_MMS_MOCK_CALL member=… sig=…`) so the
host can *measure* which members the app wanted. Values are fixture content the
operator supplies (`NAC_MMS_MOCK_TRACKS`), and every emitted value is logged as
fixture (`NAC_MMS_MOCK_FIXTURE …`) — nothing is presented as real-car data.

Design rule: **the first mock is a pure call recorder that answers only what
the shipped introspection XML proves**, so the very first runtime run is a
measurement of the provider contract (which members, in which order) rather
than a guess. The reply set grows only from what that run observed, and each
addition is documented here with the evidence path.

---

## B. Settings — pinned contract

### B.1 What renders today and what is missing

`evidence/cloud-20261125-settings7/01-settings-open.png` is a **real** Settings
frame (33786 px, shipped `SettingsApp`): tabs `OPTIONS / Profile 1 / Profile 2 /
Profile 3`, an empty picture box and the placeholder text `No profile`. The
frame proves the app and its QML render; the *content* is missing.

`TabProfile.qml` fills the name from:

```qml
function textForLabelUserProfileName() {
    if (SettingsApi.selectedUserName !== "" &&
            SettingsApi.selectedUserName.charCodeAt(0) !== 0x00)
        return SettingsApi.selectedUserName
    ...  // falls back to custom_1305..1307 (the "Profile N" placeholders)
}
```

So the pixel-level gap is `SettingsApi.selectedUserName`. `SettingsApi` is a
QSF client (`libdeclarative_settingsapiplugin.so.1.0.0`, service doc
`com.basyskom.SettingsApiInterface/1.0`) — the same shape as MediaApi, i.e. a
lower layer that talks to a provider.

### B.2 Provider candidate and the open question

The Settings adaptor exports `getProfileName(i) -> s` and
`sgnProfileNameChanged(i)`, and the AFW profile backend is
`com.ovip.afw.ProfileManagement`
(`/com/ovip/afw/ProfileManagement/ProfileManagementService`,
`com.ovip.afw.ProfileManagement.ProfileManagementService.ProfileManagementServiceInterface`).
The shipped `libNacProfileMock.so` already owns that name for Climate's
user-switch, so no new owner is needed *if* the SettingsApi lower layer reads
it.

**Open question (measurement, not guess):** whether `SettingsApi.selectedUserName`
is served by `com.ovip.afw.ProfileManagement` on the system bus or by an
in-process/Session-bus path. Discriminating observation: with
`NAC_TILE_DBUS_TRACE=1` on the Settings launch, the bridge logs every outbound
call; the run that answers this is in §D. No Settings content mock is written
before that line exists in evidence.

---

## C. Tooling built in this lane

| file | role |
|---|---|
| `emulator-rt/guest-src/nac_mms_mock.c` | `libNacMmsMock.so`: owns `com.contiautomotive.Multimedia`, records every call, answers only pinned members |
| `tools/mms_provider_witness.py` | one-boot witness: starts MMS (or the mock on `NAC_MMS_MODE=mock`), opens the Media tile through the stock launcher, captures the app stream + the provider call list |
| `tests/test_mms_provider_contract.py` | offline pins: the two `*DataService.xml` busnames are the app's own names, `IMediaServices` bus is `com.contiautomotive.Multimedia`, MMS config paths, MEDIA_0008 model binding, mock never clobbers MMS |

Marker vocabulary:

```
NAC_MMS_NAME_OWNED name=com.contiautomotive.Multimedia pid=…
NAC_MMS_NAME_BUSY                 (real MMS already owns it — mock stands down)
NAC_MMS_MOCK_CALL member=… iface=… sig=… n=…
NAC_MMS_MOCK_FIXTURE key=… value=…
NAC_MMS_MOCK_DONE calls=… fixtures=…
```

---

## D. Runtime result

See the run report appended below after the gated boot. Any statement here is
`no-claim` until a marker line from the evidence directory backs it.
