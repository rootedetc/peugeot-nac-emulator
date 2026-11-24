/* ************************************************************************
* Copyright (c) Continental AG and subsidiaries 2012
* All rights reserved
*
* The reproduction, transmission or use of this document or its contents is
* not permitted without express written authority.
* Offenders will be liable for damages. All rights, including rights created
* by patent grant or registration of a utility model or design, are reserved.
* ************************************************************************/

import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0
import QtQuick.Layouts 1.1
import HMIBWEnum 1.0

Item
{
    id: idScreenUILogicZ5_DS
    height: ScreenInfo.dpiPx(90)
    width: ScreenInfo.dpiPx(800)

    property bool isCleanCabin: StatusLineApi.isCleanCabinOnlyVisible
    onIsCleanCabinChanged:{
        groupClimate.item.cleanCabin = StatusLineApi.isCleanCabinOnlyVisible
    }

    Rectangle
    {
        anchors.top: statusBarRow.top
        anchors.bottom: statusBarRow.bottom
        anchors.left: statusBarRow.left
        anchors.right: parent.right
        opacity: statusBarRow.state === "SMALL" ? 1 : 0.01
        color: statusBarRow.state === "SMALL" ? Style.ambiance.color_black : Style.ambiance.global_header_background_color
    }

    MiniStatusBarHelper
    {
        id: miniStatusBarHelper
    }

    Connections
    {
        target: screenManager
        onSgnFocusGained: idScreenUILogicZ5_DS.visible = true
        onSgnFocusLost: idScreenUILogicZ5_DS.visible = false
    }

    FooterHeaderSeparator
    {
        id: statusLineBottomBorder
        anchors.bottom: statusBarRow.bottom
        anchors.right: parent.right
        anchors.left: parent.left
        visible: false
    }

    Image {
        id: backgroundNotification

        source: notificationButton.pressed ? "image://ambiance/common_util/carmin_button_statusline_clicked"
                                           : "image://ambiance/common_util/carmin_button_statusline"
        visible: StatusLineApi.isNotificationButtonVisible
        width: ScreenInfo.dpiPx(90)

        IconButton
        {
            id: notificationButton
            visible: backgroundNotification.width > 0
            showButtonBackground: false
            anchors.centerIn: parent
            maskSource: backgroundNotification
            alphaThreshhold: 0.99
            onClicked: screenManager.requestShow(HMI_2114)

            Image
            {
                id: icon
                anchors.centerIn: parent

                Image {
                    id: animationImage
                    opacity: 0
                    anchors.centerIn: parent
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
            }

            state: StatusLineApi.isNotificationButtonVisible === true ? NotificationListApi.isListEmpty : "MiniStatusBar"
            states: [
                State {
                    name: "0"
                    PropertyChanges {
                        target: icon
                        source: notificationButton.pressed ? "image://ambiance/common_util/0917_Notification_Tiny_WhiteBg_Click"
                                                           : "image://ambiance/common_util/0917_Notification_Tiny_WhiteBg"
                    }
                    PropertyChanges {
                        target: animationImage
                        opacity: 0
                    }
                },
                State {
                    name: "1"
                    PropertyChanges {
                        target: icon
                        source: notificationButton.pressed ? "image://ambiance/common_util/0917_Notification_Tiny_WhiteBg_vert_Click"
                                                           : "image://ambiance/common_util/0917_Notification_Tiny_WhiteBg_vert"
                    }
                    PropertyChanges {
                        target: notificationAnimation
                        running: true
                    }
                },
                State {
                    name: "MiniStatusBar"
                    PropertyChanges {
                        target: icon
                        source: ""
                    }
                }

            ]
        }
    }


    GroupLoader
    {
        id: groupTemperature

        height: statusBarRow.height
        width: ScreenInfo.dpiPx(90)
        anchors.left: backgroundNotification.right
        anchors.leftMargin: ScreenInfo.dpiPx(-30)
        anchors.top: parent.top
        group: GroupProviderApi.groupStatusLineTemperature
        visibility: StatusLineApi.isTemperatureGroupVisible

        onGroupChanged:
        {
            item.state = StatusLineApi.statusBarState
        }
    }

    RowLayout
    {
        id: statusBarRow

        height: ScreenInfo.dpiPx(54)
        anchors.top: idScreenUILogicZ5_DS.top
        anchors.left: groupTemperature.right
        anchors.right: settingsButton.left

        Separator.visible: true
        spacing: 0

        state: StatusLineApi.statusBarState

        states: [
            State
            {
                name: "NORMAL"

                PropertyChanges { target: statusBarRow; height: ScreenInfo.dpiPx(54) }

                PropertyChanges { target: settingsButton; visible: true }

                PropertyChanges { target: statusLineBottomBorder; visible: false }

                PropertyChanges { target: groupTemperature; anchors.left: backgroundNotification.right }
                PropertyChanges { target: groupTemperature; anchors.leftMargin: ScreenInfo.dpiPx(-30) }
            },
            State
            {
                name: "SMALL"

                PropertyChanges { target: statusBarRow; height: miniStatusBarHelper.miniStatusBarHeight }
                PropertyChanges { target: statusBarRow; Separator.visible: false }
                PropertyChanges { target: statusBarRow; anchors.left: idScreenUILogicZ5_DS.left }
                PropertyChanges { target: statusBarRow; anchors.right: idScreenUILogicZ5_DS.right }

                PropertyChanges { target: settingsButton; visible: false }

                PropertyChanges { target: statusLineBottomBorder; visible: true }

                PropertyChanges { target: groupTemperature; anchors.left: idScreenUILogicZ5_DS.left }
                PropertyChanges { target: groupTemperature; anchors.leftMargin: 0 }
            }
        ]

        onStateChanged:
        {
            groupTemperature.item.initState(StatusLineApi.statusBarState)
            groupClimate.item.initState(StatusLineApi.statusBarState)
            console.log("ScreenUILogicZ5_DS: statusbar state changed: " + StatusLineApi.statusBarState)
        }

        GroupLoader
        {
            id: groupNavigation

            Layout.fillHeight: true
            width: ScreenInfo.dpiPx(130)
            //visible condition is very ugly, need to find a better solution
            visible: groupNavigation.item && groupNavigation.item.hasContent && StatusLineApi.isNavigationGroupVisible &&
                     ((!StatusLineApi.isPhoneGroupVisible && StatusLineApi.isClimateGroupVisible)
                      || (!StatusLineApi.isClimateGroupVisible && groupAudio.visible))
            group: GroupProviderApi.groupStatusLineNavigation
            visibility: StatusLineApi.isNavigationGroupVisible

            onVisibleChanged:
            {
                groupAudio.width = groupClimate.visible ? ScreenInfo.dpiPx(80) : ScreenInfo.dpiPx(300)
                groupClimate.visible ? groupAudio.item.initState("SMALL") : groupAudio.item.initState("NORMAL")
            }

            VerticalSeparator
            {
                visible: parent.visible && !groupNavigation.item.buttonPressed
                anchors.right: parent.left
                anchors.rightMargin: ScreenInfo.dpiPx(-2)
            }
        }

        Item
        {
            id: nav_offboard_placeholder
            width: ScreenInfo.dpiPx(130)
            visible: statusBarRow.state === "SMALL"
        }

        GroupLoader
        {
            id: groupAudio

            width: groupClimate.visible ? ScreenInfo.dpiPx(80) : ScreenInfo.dpiPx(300)
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: !StatusLineApi.isClimateGroupVisible || StatusLineApi.isPhoneGroupVisible
            group: StatusLineApi.isAudioRadioGroupVisible ? GroupProviderApi.groupStatusLineRadio :
                    StatusLineApi.isAudioMediaGroupVisible ? GroupProviderApi.groupStatusLineMedia :
                    StatusLineApi.isVideoGroupVisible ? GroupProviderApi.groupStatusLineVideo :
                    StatusLineApi.isPhoneGroupVisible ? GroupProviderApi.groupStatusLinePhone : ''
            visibility: StatusLineApi.isAudioRadioGroupVisible || StatusLineApi.isAudioMediaGroupVisible ||
                        StatusLineApi.isVideoGroupVisible || StatusLineApi.isPhoneGroupVisible

            onVisibleChanged:
            {
                width = groupClimate.visible ? ScreenInfo.dpiPx(80) : ScreenInfo.dpiPx(300)
                groupClimate.visible ? item.initState("SMALL") : item.initState("NORMAL")
            }

            onGroupChanged:
            {
                groupClimate.visible ? item.initState("SMALL") : item.initState("NORMAL")
            }

            VerticalSeparator
            {
visible: groupClimate.visible ? groupAudio.visible && (groupAudio.item ? !groupAudio.item.buttonPressed : true) :
                                                groupNavigation.visible ? groupAudio.visible && !groupNavigation.item.buttonPressed &&
                                                                          ((StatusLineApi.isPhoneGroupVisible && !groupAudio.item.buttonPressed) ||
                                                                            (!StatusLineApi.isPhoneGroupVisible && !groupAudio.item.buttonSourcePressed))
                                                                        : groupAudio.visible &&
                                                                          ((StatusLineApi.isPhoneGroupVisible && !groupAudio.item.buttonPressed) ||
                                                                            (!StatusLineApi.isPhoneGroupVisible && (groupAudio.item != null ? !groupAudio.item.buttonSourcePressed: true)))

                anchors.right: parent.left
                anchors.rightMargin: ScreenInfo.dpiPx(-2)
            }
        }

        GroupLoader
        {
            id: groupClimate

            width: ScreenInfo.dpiPx(300)
            Layout.fillWidth: statusBarRow.state !== "SMALL"
            Layout.fillHeight: true
            visible: StatusLineApi.isClimateGroupVisible
            group: GroupProviderApi.groupStatusLineClimate

            onVisibleChanged:
            {
                groupAudio.width = groupClimate.visible ? ScreenInfo.dpiPx(80) : ScreenInfo.dpiPx(300)
                groupClimate.visible ? groupAudio.item.initState("SMALL") : groupAudio.item.initState("NORMAL")
            }


            onGroupChanged:
            {
                item.initState(StatusLineApi.statusBarState)
                item.cleanCabin = StatusLineApi.isCleanCabinOnlyVisible
            }

            VerticalSeparator
            {
visible: parent.visible && StatusLineApi.statusBarState === "NORMAL" && ( groupClimate.item != null ? !groupClimate.item.buttonPressed : true) &&
                         ((groupAudio.visible && ( groupAudio.item != null ? !groupAudio.item.buttonPressed : true)) ||
                          (groupNavigation.visible && !groupNavigation.item.buttonPressed) ||
                          (!groupNavigation.visible && !groupAudio.visible))
                anchors.right: parent.left
                anchors.rightMargin: ScreenInfo.dpiPx(-2)
            }
        }
    }

    Button
    {
        id: settingsButton

        width: groupGeolocalisation.visible ? ScreenInfo.dpiPx(170): ScreenInfo.dpiPx(140)
        height: statusBarRow.height
        visible: true
        anchors.right:parent.right
        onClicked:
        {
            if(softkeyController) softkeyController.send(HMIBWEnum.SETTINGS_MENU);
        }

        RowLayout
        {
            id: rowLayout
            GroupLoader
            {
                id: groupTime

                height: settingsButton.height
                width: ScreenInfo.dpiPx(120)
                Layout.fillWidth: true
                Layout.fillHeight: true
                group: GroupProviderApi.groupStatusLineTime
                visibility: StatusLineApi.isTimeGroupVisible

                VerticalSeparator
                {
                    visible: parent.visibility && !settingsButton.pressed &&
                             ((groupClimate.visible && (groupClimate.item != null ? !groupClimate.item.buttonPressed:true)) ||
                              (!groupClimate.visible && groupAudio.visible && StatusLineApi.isPhoneGroupVisible && !groupAudio.item.buttonPressed) ||
                              (!groupClimate.visible && groupAudio.visible && !StatusLineApi.isPhoneGroupVisible && 
			       		(groupAudio.item != null ? !groupAudio.item.buttonLabelPressed : true)))

                    anchors.left: parent.left
                    anchors.leftMargin: ScreenInfo.dpiPx(-2)
                }

                Binding
                {
                    target: groupTime.item
                    property: "pressed"
                    value: settingsButton.pressed
                }
            }

            Item
            {
                width: ScreenInfo.dpiPx(5)
                height: ScreenInfo.dpiPx(5)
                visible: groupGeolocalisation.visible
            }

            GroupLoader
            {
                id: groupGeolocalisation
                height: settingsButton.height
                width: ScreenInfo.dpiPx(23)
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: item.visibility
                group: GroupProviderApi.groupStatusLineGeolocalisation

                Binding
                {
                    target: groupGeolocalisation.item
                    property: "pressed"
                    value: settingsButton.pressed
                }
            }
        }
    }

}
