import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0
import HMIBWEnum 1.0

Item {

    id: idRWHDScreenUILogicZ5
    height: ScreenInfo.height
    width: 320
    x: 1600

    property bool isCleanCabin: StatusLineApi.isCleanCabinOnlyVisible
    onIsCleanCabinChanged:{
        rightClimateGroup.item.cleanCabin = StatusLineApi.isCleanCabinOnlyVisible
    }

    Column
    {
        anchors.fill: parent
        spacing: 0

        GroupLoader
        {
            id: groupTime
            height: 85
            width: parent.width
            group: GroupProviderApi.groupStatusLineTime
            visibility: StatusLineApi.isTimeGroupVisible
        }
        Item
        {
            height: 114
            width: parent.width

            IconButton
            {
                id: settingsButton
                height: 114
                width: parent.width + 100
                anchors.horizontalCenterOffset: -50
                iconSource: "0038_Setting_little"
                onClicked: if(softkeyController) softkeyController.send(HMIBWEnum.SETTINGS_MENU)
                showButtonBackground:false

                Image{
                    id:backgroundIMG
                    source: "image://ambiance/statusbar_WHD_4_click"
                    anchors.top: parent.top
                    anchors.topMargin: 1
                    anchors.right:parent.right
                    anchors.rightMargin: 100
                    visible: settingsButton.pressed
                    z:-1

                }
            }
        }

        GroupLoader
        {
            id: rightClimateGroup
            height: 419
            width: parent.width

            group: GroupProviderApi.groupStatusLineWHDClimateRight
            visibility: StatusLineApi.isClimateGroupVisible
        }

    }
}
