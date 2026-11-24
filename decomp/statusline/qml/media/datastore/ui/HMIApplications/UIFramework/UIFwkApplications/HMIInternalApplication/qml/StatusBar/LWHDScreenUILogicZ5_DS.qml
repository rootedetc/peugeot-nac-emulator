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

Item {
    id: idLWHDScreenUILogicZ5

    height: ScreenInfo.height
    width: 320

    Image {
        id: backgroundNotification

        source: notificationButton.pressed ? "image://ambiance/common_util/carmin_button_statusline_clicked"
                                           : "image://ambiance/common_util/carmin_button_statusline"
        // notification button always on top
        z: 2

        IconButton {
            id: notificationButton

            visible: backgroundNotification.width > 0
            showButtonBackground: false
            onClicked: screenManager.requestShow(HMI_2114)
            anchors.fill: parent
            maskSource: backgroundNotification
            alphaThreshhold: 0.5

            Image {
                id: animationImage

                anchors.centerIn: parent
                opacity: 0
                source: "image://ambiance/common_util/0917_Notification_Tiny_WhiteBg_info"
                SequentialAnimation {
                    id: notificationAnimation
                    running: false
                    loops: 20
                    onRunningChanged:
                        if(running === false)
                            animationImage.opacity = 0
                    NumberAnimation {
                        target: animationImage
                        duration: 250
                        properties: "opacity"
                        from: 0
                        to: 1
                        easing.type: Easing.InCubic
                    }
                    NumberAnimation {
                        target: animationImage
                        duration: 250
                        properties: "opacity"
                        from: 1
                        to: 0
                        easing.type: Easing.InCubic
                    }
                }
            }

            state: NotificationListApi.isListEmpty
            states: [
                State {
                    name: "0"
                    PropertyChanges {
                        target: notificationButton
                        iconSource: pressed ? "../common_util/0917_Notification_Tiny_WhiteBg_Click"
                                            : "../common_util/0917_Notification_Tiny_WhiteBg"
                    }
                    PropertyChanges {
                        target: animationImage
                        opacity: 0
                    }
                },
                State {
                    name: "1"
                    PropertyChanges {
                        target: notificationButton
                        iconSource: pressed ? "../common_util/0917_Notification_Tiny_WhiteBg_vert_Click"
                                            :  "../common_util/0917_Notification_Tiny_WhiteBg_vert"
                    }
                    PropertyChanges {
                        target: notificationAnimation
                        running: true
                    }
                }
            ]
        }
    }

    Column {
        anchors.fill: parent

        Item {
            width: parent.width
            height: 247

            GroupLoader {
                id: groupTemperature
                height: 77
                width: 250
                group: GroupProviderApi.groupStatusLineTemperature
            }

            GroupLoader {
                id: navigationPhoneGroup
                height: 203
                width: parent.width
                anchors.top: groupTemperature.bottom
                group: (StatusLineApi.isPhoneGroupVisible === true) ? GroupProviderApi.groupStatusLinePhone
                                                                    : configuration.prB0Variant ?  0 : GroupProviderApi.groupStatusLineNavigation
            }
        }

        GroupLoader {
            id: leftClimateGroup

            // needs an higher Z same as visually looks like
            z: 1
            height: 330
            width: parent.width
            group: GroupProviderApi.groupStatusLineWHDClimateLeft
            visibility: StatusLineApi.isClimateGroupVisible

            Binding {
                target: leftClimateGroup.item
                property: "cleanCabin"
                value: StatusLineApi.isCleanCabinOnlyVisible
                when: leftClimateGroup.item != null
            }
        }

        GroupLoader {
            id: seatLeft

            height: 143
            width: parent.width
            group: GroupProviderApi.groupStatusLineWHDSeatLeft
            visibility: StatusLineApi.isSeatsGroupVisible
        }
    }

    // this object is for whd 12p dead zone, to not have a tactil zone outside the screen visible,
    //condition of visibility with carline_3 only
    MouseArea {
        id: dead_zone_left

        height: 1000
        width: 300
        x: -250
        visible: DynamicImageSwitcher.carline === ("carline_3")
        rotation: -7
        propagateComposedEvents: false
        preventStealing: true
    }
}

