Optional guest service hooks.

One self-contained .sh file per mock/service stack. rt-start.sh sources each
file (lexical order) after the real org.ovip.uifwk master is up and before the
HMI/apps start. A hook must return promptly; start long-lived processes in the
background and print NAC_RT_SERVICE_* markers for evidence.

Planned hooks:
  10-vehicle-data.sh   mock CAN/vehicle values + CarInfo/climate feeds
  20-statusline.sh     clock/date/temperature data path
  30-radio-audio.sh    tuner/audio mock + RadioApp/AudioApp
  40-nav-internet.sh   NavKit/GenKit + connman mock
  50-phone.sh          HFC/telephony/BT mock (optional; current lane works)
