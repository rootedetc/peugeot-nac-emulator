/************************************************************************
* Copyright (c) Continental AG and subsidiaries 2016
* All rights reserved
*
* The reproduction, transmission or use of this document or its contents is
* not permitted without express written authority.
* Offenders will be liable for damages. All rights, including rights created
* by patent grant or registration of a utility model or design, are reserved.
************************************************************************/

import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0
import HMIBWEnum 1.0

Item {
    id: idRWHDScreenUILogicZ5

    height: ScreenInfo.height
    width: 320
    x: 1600

    Column {
        anchors.fill: parent
        spacing: 0

        Item {
            id: groupTop

            width: parent.width
            height: 247

            GroupLoader {
                id: groupTime

                width: 172
                height: 80
                anchors.horizontalCenter: parent.horizontalCenter
                group: GroupProviderApi.groupStatusLineTime
                visibility: StatusLineApi.isTimeGroupVisible
            }

            GroupLoader {
                id: groupGeolocalisation

                anchors.right: parent.right
                height: 80
                width: 90
                visible: item.visibility
                group: GroupProviderApi.groupStatusLineGeolocalisation
            }

            Image {
                id: backgroundSettings

                source: "image://ambiance/common_util/SatusLine12_Top_Click"
                visible: settingsButton.pressed
                width: sourceSize.width
                height: sourceSize.height
                anchors.right: parent.right
                anchors.rightMargin: 2
                anchors.top: parent.top
                anchors.topMargin: 2
                mirror: true
            }

            BaseButton {
                id: settingsButton

                anchors.fill: backgroundSettings
                maskSource: backgroundSettings
                alphaThreshhold: 0.01
                releaseSoundId: "tactile"

                Image {
                    anchors.centerIn: parent
                    anchors.horizontalCenterOffset: 30
                    anchors.verticalCenterOffset: 20
                    source: settingsButton.pressed ? "image://iconclicked/0038_Setting_little" :
                                               "image://icontactile/0038_Setting_little"
                }

                onClicked: if(softkeyController) softkeyController.send(HMIBWEnum.SETTINGS_MENU)
            }
        }

        GroupLoader {
            id: rightClimateGroup

            // needs an higher Z same as visually looks like
            z: 1
            height: 330
            width: parent.width
            group: GroupProviderApi.groupStatusLineWHDClimateRight
            visibility: StatusLineApi.isClimateGroupVisible

            Binding {
                target: rightClimateGroup.item
                property: "cleanCabin"
                value: StatusLineApi.isCleanCabinOnlyVisible
                when: rightClimateGroup.item != null
            }
        }

        GroupLoader {
            id: rightSeatGroup

            height: 143
            width: parent.width
            group: GroupProviderApi.groupStatusLineWHDSeatRight
            visibility: StatusLineApi.isSeatsGroupVisible
        }
    }

    MouseArea {
        id: dead_zone_right

        height: 1000
        width: 300
        anchors.right: parent.right
        anchors.rightMargin: -250
        rotation: 7
        visible: DynamicImageSwitcher.carline === ("carline_3")
        propagateComposedEvents: false
        preventStealing: true
    }
}
