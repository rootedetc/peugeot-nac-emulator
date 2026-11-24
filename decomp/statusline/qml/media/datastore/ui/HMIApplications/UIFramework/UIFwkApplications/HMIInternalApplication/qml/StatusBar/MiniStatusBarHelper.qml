import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0
Item {
    //For 9HD screens, the scalling is done a bit different, and we will have a resize with 0.9375 applied to the size of the qml.
    //In order to ensure the 40px size for the ministatusbar, the decision was to completely exclude the statusbar from the scaling process

    property int miniStatusBarHeight: ScreenInfo.displayCategory === ScreenInfo.HD9 ? 40 :
                                    ( ScreenInfo.displayCategory === ScreenInfo.HD ? ScreenInfo.dpiPx(25) : ScreenInfo.dpiPx(StatusLineApi.miniStatusLineHeightSD))

    Component.onCompleted:
    {
        console.log("MiniStatusBarHelper W4 height : "+ miniStatusBarHeight + " displayCategory: " + ScreenInfo.displayCategory)
    }

}

