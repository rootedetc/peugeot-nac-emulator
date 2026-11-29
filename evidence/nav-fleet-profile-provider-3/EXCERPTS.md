# Verbatim excerpts - nav canary run (slot 3, 2026-11-29)

## hook order
NAC_MOCK_NET_WATCH=apps,nav
NAC_RT_SERVICE_HOOK 41-navcore-mock.sh
NAC_RT_SERVICE_HOOK 42-nav-profile-provider.sh
NAC_RT_SERVICE_HOOK 43-nav-provider-canary.sh
NAC_RT_SERVICE_HOOK 93-dbus-watch.sh
NAC_RT_SERVICE_HOOK 94-luc-session.sh

## provider hook started (the round-3 line)
NAC_MOCK_PROFILE_PROVIDER_HOOK start=/tmp/nac/libNacProfileProvider.so sock=/run/navkit/activeuserprofilemanager
-rw-r--r--    1 root     root           113 Nov 24 12:13 /tmp/nac-profile-provider.log
SIX_NAV_PROVIDER_LOG_END
SIX_NAV_ENGINE_LOG
ls: /media/datastore_rw/nav/navengine/logging: No such file or directory

## navigator canary + engine log + backtrace head
SIX_NAV_ENGINE_LOG_END
SIX_NAV_CANARY
cat: can't open '/tmp/nac-canary.log': No such file or directory
SIX_NAV_CANARY_END
SIX_NAV_NAVKIT_LIVE
NAC_STAT_SPY open64 path=/Data/mnt-wt/navkit/shared_public/wt.itz-journal flags=131138 rc=42 errno=0
NAC_STAT_SPY open64 path=/Data/mnt-wt/navkit/shared_public flags=0 rc=43 errno=0
NAC_PCL_SPY g_dbus_proxy_call_sync dest=org.genivi.NodeStateManager iface=org.genivi.NodeStateManager.Consumer member=RegisterShutdownClient ok=0x75d0b6c0
FINGERPRINT_MAGIC 0x37c7571c
==============================| NavKitApp version 0.0.290 Starting...
[N] RDSTMCService CRDSTMCService::CRDSTMCService
[N] RDSTMCServiceLinux CRDSTMCServiceLinux
CTextFactoryDataTree::Open : file emulator-fdt.txt does not exist: No such file or directory.
