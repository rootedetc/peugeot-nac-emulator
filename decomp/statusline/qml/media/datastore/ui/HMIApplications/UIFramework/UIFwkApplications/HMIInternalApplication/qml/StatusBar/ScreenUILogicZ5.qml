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

Item
{
    id: idScreenUILogicZ5
    height: ScreenInfo.dpiPx(55)
    width: ScreenInfo.dpiPx(800)

    MiniStatusBarHelper
    {
        id: miniStatusBarHelper
    }

// cleanCabin - property defined in ClimateGroup; used to get the state isCleanCabinOnlyVisible in order to decide what do display in the climate group
    property bool isCleanCabin: StatusLineApi.isCleanCabinOnlyVisible
    onIsCleanCabinChanged:{
        groupClimate.item.cleanCabin = StatusLineApi.isCleanCabinOnlyVisible
    }

    Rectangle
    {
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: statusBarRow.bottom
        opacity: statusBarRow.state === "SMALL" ? 1 : 0.01
        color: statusBarRow.state === "SMALL" ? Style.ambiance.color_black : Style.ambiance.global_header_background_color
    }

    Connections
    {
        target: screenManager
        onSgnFocusGained: idScreenUILogicZ5.visible = true
        onSgnFocusLost: idScreenUILogicZ5.visible = false
    }

    Image
    {
        id: statusLineBottomBorderImage

        width: parent.width
        source: "image://ambiance/StatusDot"
        anchors.bottom: statusBarRow.bottom
        visible: false
    }

    FooterHeaderSeparator
    {
        id: statusLineBottomBorderSeparator

        anchors.bottom: statusBarRow.bottom
        anchors.right: parent.right
        anchors.left: parent.left
        color: Style.ambiance.global_header_bottom_line_color
        height: Style.ambiance.global_header_bottom_line_height
        visible: false
    }

    GroupLoader
    {
        id: groupTemperature

        height: statusBarRow.height
        width: ScreenInfo.dpiPx(90)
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

        height: ScreenInfo.dpiPx(55)
        anchors.top: idScreenUILogicZ5.top
        anchors.left: groupTemperature.right
        anchors.right: groupTime.left

        Separator.visible: true
        spacing: 0

        state: StatusLineApi.statusBarState

        states: [
            State {
                name: "NORMAL"
                PropertyChanges { target: statusLineBottomBorderImage; visible: false }

                PropertyChanges { target: statusLineBottomBorderSeparator; visible: false }
            },
            State {
                name: "SMALL"
                PropertyChanges { target: statusBarRow; height: miniStatusBarHelper.miniStatusBarHeight }
                PropertyChanges { target: statusBarRow; anchors.right:idScreenUILogicZ5.right }
                PropertyChanges { target: statusBarRow; anchors.left: idScreenUILogicZ5.left }
                PropertyChanges { target: statusBarRow; Separator.visible: false }

                PropertyChanges { target: statusLineBottomBorderImage; visible: SystemInfo.universeName !== "TOYOTA" || "GM" }

                PropertyChanges { target: statusLineBottomBorderSeparator; visible: SystemInfo.universeName === "TOYOTA" || "GM" }

            }
        ]

        onStateChanged:
        {
            groupTemperature.item.initState(StatusLineApi.statusBarState)
            groupClimate.item.initState(StatusLineApi.statusBarState)
            console.log("ScreenUILogicZ5: statusbar state changed: " + StatusLineApi.statusBarState)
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
                groupAudio.width = groupClimate.visible ? ScreenInfo.dpiPx(60) : ScreenInfo.dpiPx(300)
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

            Layout.fillHeight: true
            Layout.fillWidth: statusBarRow.state !== "SMALL" && (!groupClimate.visible || !groupNavigation.visible)
            Layout.maximumWidth: groupClimate.visible ?  ScreenInfo.dpiPx(78) : ScreenInfo.dpiPx(470)
            width: (groupClimate.visible === true) ? ScreenInfo.dpiPx(60) : ScreenInfo.dpiPx(300)
            visible: !StatusLineApi.isClimateGroupVisible || StatusLineApi.isPhoneGroupVisible
            group: StatusLineApi.isAudioRadioGroupVisible ? GroupProviderApi.groupStatusLineRadio :
                    StatusLineApi.isAudioMediaGroupVisible ? GroupProviderApi.groupStatusLineMedia :
                    StatusLineApi.isVideoGroupVisible ? GroupProviderApi.groupStatusLineVideo :
                    StatusLineApi.isPhoneGroupVisible ? GroupProviderApi.groupStatusLinePhone : ''
            visibility: StatusLineApi.isAudioRadioGroupVisible || StatusLineApi.isAudioMediaGroupVisible ||
                        StatusLineApi.isVideoGroupVisible || StatusLineApi.isPhoneGroupVisible

            onVisibleChanged:
            {
                width = groupClimate.visible ? ScreenInfo.dpiPx(60) : ScreenInfo.dpiPx(300)
                groupClimate.visible ? item.initState("SMALL") : item.initState("NORMAL")
            }

            onGroupChanged:
            {
                groupClimate.visible ? item.initState("SMALL") : item.initState("NORMAL")
            }

            VerticalSeparator
            {
visible: groupClimate.visible ? groupAudio.visible && (groupAudio.item != null ? !groupAudio.item.buttonPressed : true) :
                                                groupNavigation.visible ? groupAudio.visible && !groupNavigation.item.buttonPressed &&
                                                          ((StatusLineApi.isPhoneGroupVisible && (groupAudio.item != null ? !groupAudio.item.buttonPressed : true)) ||
                                                           (!StatusLineApi.isPhoneGroupVisible && (groupAudio.item != null ? !groupAudio.item.buttonSourcePressed : true)))
                                                           : groupAudio.visible &&
                                                           ((StatusLineApi.isPhoneGroupVisible && (groupAudio.item != null ? !groupAudio.item.buttonPressed : true)) ||
                                                           (!StatusLineApi.isPhoneGroupVisible && (groupAudio.item != null ? !groupAudio.item.buttonSourcePressed : true)))
                anchors.right: parent.left
                anchors.rightMargin: ScreenInfo.dpiPx(-2)
            }
        }

        GroupLoader
        {
            id: groupClimate

            width: ScreenInfo.dpiPx(300)
            Layout.fillWidth: statusBarRow.state !== "SMALL" && (!groupNavigation.visible || !groupAudio.visble)
            Layout.fillHeight: true
            visible: StatusLineApi.isClimateGroupVisible
            group: GroupProviderApi.groupStatusLineClimate

            onVisibleChanged:
            {
                groupAudio.width = groupClimate.visible ? ScreenInfo.dpiPx(60) : ScreenInfo.dpiPx(300)
                groupClimate.visible ? groupAudio.item.initState("SMALL") : groupAudio.item.initState("NORMAL")
            }

            onGroupChanged:
            {
                item.initState(StatusLineApi.statusBarState)
                item.cleanCabin = StatusLineApi.isCleanCabinOnlyVisible
            }

            VerticalSeparator
            {
                visible: parent.visible && StatusLineApi.statusBarState === "NORMAL" && !groupClimate.item.buttonPressed &&
                         ((groupAudio.visible && (groupAudio.item != null ? !groupAudio.item.buttonPressed : true)) ||
                          (groupNavigation.visible && !groupNavigation.item.buttonPressed) ||
                          (!groupNavigation.visible && !groupAudio.visible))
                anchors.right: parent.left
                anchors.rightMargin: ScreenInfo.dpiPx(-2)
            }
        }

        IconButton
        {
            id: notificationButton

            implicitHeight: parent.height
            implicitWidth: ScreenInfo.dpiPx(80)
            visible: StatusLineApi.isNotificationButtonVisible

            RowLayout
            {
                id: layout
                anchors.fill: parent
                anchors.leftMargin: Style.ambiance.global_margin_1
                anchors.rightMargin: Style.ambiance.global_margin_1
                spacing: 0

                GroupLoader
                {
                    id: groupGeolocalisation

                    Layout.fillHeight: true
                    width: ScreenInfo.dpiPx(23)
                    Layout.fillWidth: true
                    visible: item.visibility
                    group: GroupProviderApi.groupStatusLineGeolocalisation
                }

                Binding
                {
                    target: groupGeolocalisation.item
                    property: "pressed"
                    value: notificationButton.pressed
                }

                Image
                {
                    id: icon
                    property string iconPath : "0917_Notification_Tiny"
                    Layout.alignment: Qt.AlignCenter
                    source: notificationButton.pressed === true ? "image://iconClicked/" + iconPath
                                                                : "image://iconTactile/" + iconPath

                    Image {
                        id: animationImage
                        opacity: 0
                        anchors.centerIn: parent
                        source: "image://iconTactile/0917_Notification_Tiny_WhiteBg_vert"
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

                Item
                {
                    width: ScreenInfo.dpiPx(5)
                    visible: groupGeolocalisation.visible
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                }
            }

            VerticalSeparator
            {
                visible: notificationButton.visible && !notificationButton.pressed &&
                    ((groupClimate.visible && !groupClimate.item.buttonPressed) ||
                    (!groupClimate.visible && groupAudio.visible && StatusLineApi.isPhoneGroupVisible && (groupAudio.item != null ? !groupAudio.item.buttonPressed : true)) ||
                    (!groupClimate.visible && groupAudio.visible && !StatusLineApi.isPhoneGroupVisible && (groupAudio.item != null ? !groupAudio.item.buttonLabelPressed : true)))
                anchors.right: parent.left
                anchors.rightMargin: ScreenInfo.dpiPx(-2)
            }

            state: StatusLineApi.isNotificationButtonVisible === true ? NotificationListApi.isListEmpty : "MiniStatusBar"
            states: [
                State {
                    name: "0"
                    PropertyChanges { target: icon; iconPath: "0917_Notification_Tiny" }

                    PropertyChanges { target: animationImage; opacity: 0 }
                },
                State {
                    name: "1"
                    PropertyChanges { target: icon; iconPath: "0917_Notification_Tiny_vert" }
                    PropertyChanges { target: notificationAnimation; running: true }
                },
                State {
                    name: "MiniStatusBar"
                    PropertyChanges { target: icon; iconPath: "" }
                }
            ]
            onClicked: screenManager.requestShow(HMI_2114)
        }
    }

    GroupLoader
    {
        id: groupTime

        height: statusBarRow.height
        width: ScreenInfo.dpiPx(160)
        anchors.right: idScreenUILogicZ5.right
        group: GroupProviderApi.groupStatusLineTime
        visibility: StatusLineApi.isTimeGroupVisible

        VerticalSeparator
        {
            visible: parent.visibility && !notificationButton.pressed && !groupTime.item.buttonPressed
            anchors.right: parent.left
            anchors.rightMargin: ScreenInfo.dpiPx(-2)
        }
    }

    Component.onCompleted: console.log("ScreenUILogicZ5::onCompleted: statusbar state changed: " + StatusLineApi.statusBarState)
}
