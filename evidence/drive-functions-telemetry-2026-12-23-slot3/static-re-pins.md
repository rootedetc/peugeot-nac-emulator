# Static RE pins — Driving functions & vehicle/OBC telemetry (44.07.33.32)

Read-only disassembly of shipped binaries (no firmware bytes modified):
- `/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication` sha256 `afe6c07b48a4018582907f98e550abb71b4196e3461465285e2a2687e077eda0`
- `/usr/lib/ovip/Vehicle/DriveHMILib/libDriveHMILib.so.1.0.0`
- `/usr/lib/libdriveapi.so.1.0.0`
- `/usr/lib/ovip/Vehicle/libDiagnosisService.so.1.0.0`
- `/usr/lib/ovip/Vehicle/libPpsApplicationLogic.so.1.0.0`

## PCL push-LED mapping (CDriveDiagnosisServer::read* / fillLED)
`fillLED(presence, position, panel)` appends only when `presence == 1` and
`position != 0`; `processList()` sorts by position. Visibility requires
`Config == 1 && PanelNo == 0` in `CHMIPushLedDataHandler::updatePushLedVisibility`.
Keys seeded in `tools/native_virtual_car_probe.py` (`DRIVE_FUNCTION_ROWS`):
- CityPark p13/p14/p15 = `ERG_OVIP_D8Q_BTEL_ATT_DG_CITYPARK_PUSH_000` (1),
  `ERG_OVIP_DMH_BTEL_DG_CPAS_PUSH_POS_000` (1),
  `ERG_OVIP_DMH_BTEL_DG_CPAS_PUSH_PANEL_000` (0)
- BSM/SAM p16/p17/p18 = `ERG_D8P_BTEL_ATT_DG_SAM_PUSH_000`,
  `ERG_DMG_BTEL_DG_SAM_PUSH_POS_000`, `ERG_DMR_BTEL_DG_SAM_PUSH_PANEL_000`
- STT p7/p8/p9 = `ERG_D8T_BTEL_ATT_DG_STT_PUSH_000`,
  `ERG_DMQ_BTEL_DG_STT_PUSH_LED_POS_000`, `ERG_DN1_BTEL_DG_STT_PUSH_PANEL_000`
- DSGI p10/p11/p12 = `ERG_OVIP_DRG_BTEL_INIT_DSGI_001`,
  `ERG_OVIP_DMI_BTEL_DG_DGSI_PUSH_POS_000`, `ERG_OVIP_DMT_BTEL_DG_DGSI_PUSH_PANEL_000`
- ARTIV/Ivtra p22/p23/p24 = `ERG_OVIP_D8M_BTEL_ATT_DG_ARTIV_PUSH_000`,
  `ERG_OVIP_DMX_BTEL_DG_ARTIV_PUSH_POS_000`, `ERG_OVIP_DMU_BTEL_DG_ARTIV_PUSH_PANEL_000`
- LKA p99/p100/p101 = `ERG_DM9_BTEL_DAT_DG_LKA_PUSH_LED_000`,
  `ERG_DML_BTEL_DG_LKA_PUSH_POS_000`, `ERG_DMW_BTEL_DG_LKA_PUSH_PANEL_000`
- LPC/AFIL p29/p30/p31 = `ERG_OVIP_D8N_BTEL_ATT_DG_AFIL_PUSH_000`,
  `ERG_OVIP_DMK_BTEL_DG_AFIL_PUSH_POS_000`, `ERG_OVIP_DMV_BTEL_DG_AFIL_PUSH_PANEL_000`
- PAS/AAS p19/p20/p21 = `ERG_OVIP_DUL_BTEL_AAS_PUSH_LED_000`,
  `ERG_OVIP_DMM_BTEL_DG_AAS_PUSH_POS_000`, `ERG_OVIP_DMX_BTEL_DG_AAS_PUSH_PANEL_000`
- RVV/RLVV p0/p1/p2 = `ERG_OVIP_E09_BTEL_RVV_RVVI_PUSH_LED_000`,
  `ERG_OVIP_E4J_BTEL_RVV_RVVI_PUSH_LED_PO_000`, `ERG_OVIP_E4I_BTEL_RVV_RVVI_PUSH_LED_PA_000`
- SBM/CAFR p25/p26/p27 = `ERG_OVIP_D8L_BTEL_ATT_DG_CAFR_PUSH_000`,
  `ERG_OVIP_DMO_BTEL_DG_CAFR_PUSH_POS_000`, `ERG_OVIP_DMZ_BTEL_DG_CAFR_PUSH_PANEL_000`
- MPD/SpaceMeasure p4/p5/p6 = `ERG_OVIP_D8O_BTEL_ATT_DG_MPD_PUSH_POS_000`,
  `ERG_OVIP_DMP_BTEL_DG_MPD_PUSH_POS_000`, `ERG_OVIP_DN0_BTEL_DG_MPD_PUSH_PANEL_000`
- Check p28 `ERG_OVIP_DMB_BTEL_DAT_DG_CHECK_PUSH_000`;
  ASR p96/p97/p98 `ERG_OVIP_BTEL_ASR_PUSH_LED{,_POS,_PANEL}_000`;
  PVC p71/p72/p73 `ERG_OVIP_PVC_PUSH{,_POS,_PANEL}`;
  NV p122/p123/p124 `ERG_OVIP_EO9_BTEL_NV_PUSH_LED_000_1`,
  `ERG_OVIP_EO8_BTEL_NV_PUSH_LED_PANEL_000_1`, `ERG_OVIP_EON_BTEL_NV_PUSH_LED_POS_000_1`;
  FCW/LDW IDVR `ERG_OVIP_IDVR_{FCW,LDW}_PUSH_LED{,_PN,_PO}`.

## Vehicle info / OBC signal ids (DriveApplication + libDriveApi)
`CVehicleInfoLogic::initialize` / process handlers and `CObcLogic::initObcParam`
(all multi-byte payloads are **big-endian**; `retrieveSignalValue<T>`):
- 368 speed: 2 bytes BE, `0.01 km/h` (6000 = 60.00)
- 404 odometer: 3 bytes BE, `0.1 km`
- 487 fuel level: 1 byte, 0..100 %
- 755 range/autonomy: 2 bytes BE, km
- 752 `SIG_ID_CONSO_ODB` valid: 1 byte
- 753 `SIG_ID_AUTON_ODB` valid: 1 byte
- 754 `SIG_ID_CONSO_INSTANTANEE`: 2 bytes BE, 0.1 L/100
- 811/808 `SIG_ID_CONSO_TRAJET1/2`: 2 bytes BE, 0.1 L/100
- 810/807 `SIG_ID_DISTANCE_TRAJET1/2`: 2 bytes BE, km
- 809/806 `SIG_ID_VITESSE_MOYENNE_T1/T2`: 1 byte, km/h
- 812/813 STT stop time hour/minute: 1 byte each
- 405 ext temp raw `(raw-80)*0.5 C`; 473 day/night: 1 byte; 346/744 battery autonomy/level (ICE 0)

## Push-LED order/status feedback
Order writes are emitted by `PushLedLogic::writeToSensor` (e.g. STT writes id
129 from `CSttPushLedLogic::writeToSensor`; CityPark writes id 127 from
`CCityParkPushLedLogic::writeCityParkEvent`). Status feedback ids are registered
individually by the app (619..848 range): CityPark 447, PAS 621, LPC 622,
BSM 624, IVTRA 625, SBM 626, STT 627, LKA 628, ASR 833, RLVV 848.
`CHMIPushLedAdaptor::translateEnumValues` maps raw status bytes per HMI enum:
group A STT/LKA/PAS raw 0=OFF/2=ON; group B BSM/LPC/SBM/Ivtra/Rvv raw 1=OFF/2=ON;
ASR raw 0=OFF/3=ON. `nac_drive_state.h` models the stateful pairs.
