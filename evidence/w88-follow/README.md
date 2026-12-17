# W88 follow-up on native HOME

Base b7ec14799972440f8b548c695191a8cfb22b7f55. vehicle_tested=false, installable=false, installability_verified=false. No firmware, QML, GAL or witness changes. All runs used gated Slot 1 with the W88 QEMU binary (SHA-256 768e7664a0b6baa3df5dc547ec2d73a2f155ca052a0b0960cba4ea638e30a099).

## Original transition

The original wire console (see original-events.txt) gives stronger evidence than the detached shared-memory helper. Stock ZoneManager shows HMI_2115_MenuPopup_GeneralMenu and returns SR_SHOWN_UNFOCUSED for MenuPopup_GeneralMenuLogic at guest tick 725371. The detached registry cannot prove or disprove a local screen.

At 67.7661 s the first command is 32 (requestShow). The broker issues sgnShowInternalPanel(0) before the retry and UIAP logs sltShowLoadingPanel at 75.4514 s. The second physical press occurs at 78.43 s. Its command 2 arrives at 83.6369 s. In decomp/libHMIInternalApplication.c:12202–12286, command 2 selects the next app. Only this signal restarts the 3000 ms selectAppTimer in the shipped Carousel/MenuPopup_GeneralMenuLogic.qml. This timer cannot explain the earlier loading panel. The same decomp at 7719 maps panel zero to showLoadingPanel. Both HMIMaster::fallbackLUC (4761) and sltTriggerLoadingPanel (1309) in decomp/hmimaster-full.c can request it. The original trace lacked those caller probes.

## Witness and artwork

The 110 s wire run started the input phase before REPORT_DONE. Every frame was marked pre_report. tools/native_p0_witness.py:1149–1156 therefore included diag-01 (640 wide) and black diagnostics, even though all ten input frames were 1920x720. At line 1187 frame-dimensions also covers any zero-nonblack frame. The single run reached the report with all accepted dimensions correct, but pre-1 was black. The whd run passed genuine compositing with all ten lit but remained on LOADING.

The old guest staged WVGA icons under Pixel while Pixel_hd only received sidebar and frame images. The HD archive contains genuine 192x140 artwork. The opt-in overlay copies the original 27 PP_secondary PNGs and hardlinked trameAbiance_MenuGeneral into the Pixel_hd ambiance_1 tree in guest RAM, before HMI startup. The source archive is opened read-only. The loader preserves member bytes and validates the two hardlink targets. No synthetic icons or pixel changes.
