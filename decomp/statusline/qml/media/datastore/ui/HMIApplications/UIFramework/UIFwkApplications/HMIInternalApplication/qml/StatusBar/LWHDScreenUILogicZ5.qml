import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0
import HMIBWEnum 1.0


Item {

    id: idLWHDScreenUILogicZ5
    height: ScreenInfo.height
    width: 320

// cleanCabin - property defined in ClimateGroup; used to get the state isCleanCabinOnlyVisible in order to decide what do display in the climate group
    property bool isCleanCabin: StatusLineApi.isCleanCabinOnlyVisible
    onIsCleanCabinChanged:{
        leftClimateGroup.item.cleanCabin = StatusLineApi.isCleanCabinOnlyVisible
    }

    Column
    {
        anchors.fill: parent
        spacing: 0

        Row
        {
            height: 86
            width: parent.width
            spacing: -20

            GroupLoader
            {
                id: groupTemperature
                group: GroupProviderApi.groupStatusLineTemperature
                height: parent.height
                width: groupGeolocalisation.visible ? 160 : childrenRect.width
            }

            GroupLoader
            {
                id: groupGeolocalisation
                group: GroupProviderApi.groupStatusLineGeolocalisation
                height: parent.height
                width: 60
                visible: item.visibility
            }
        }

        Item
        {
            height: 114
            width: parent.width

            IconButton
            {
                id: notificationButton

                height: parent.height
                width: parent.width + 100
                showButtonBackground: false
                anchors.centerIn: parent
                anchors.horizontalCenterOffset: -50
                iconSource: "0917_Notification_Tiny"

                Image{
                    id: backgroundIMG
                    source: "image://ambiance/statusbar_WHD_1_click"
                    anchors.top: parent.top
                    anchors.topMargin: 0
                    anchors.left:parent.left
                    anchors.leftMargin: 100
                    visible: notificationButton.pressed
                    z:-1

                }

                Image {
                    id: animationImage
                    anchors.centerIn: parent
                    anchors.horizontalCenterOffset: 0
                    opacity: 0
                    source: "image://ambiance/PICTOS_tactile/0917_Notification_Tiny_WhiteBg_vert"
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
                            iconSource: "0917_Notification_Tiny"
                        }
                        PropertyChanges {
                            target: animationImage
                            running: true
                        }
                    },
                    State {
                        name: "1"
                        PropertyChanges {
                            target: notificationButton
                            iconSource: "0917_Notification_Tiny_vert"
                        }
                        PropertyChanges {
                            target: notificationAnimation
                            running: true
                        }
                    }
                ]

                onClicked: screenManager.requestShow(HMI_2114)
            }
        }


        GroupLoader
        {
            id: leftClimateGroup
            height: 256
            width: parent.width
            group: GroupProviderApi.groupStatusLineWHDClimateLeft
            visibility: StatusLineApi.isClimateGroupVisible
        }


        GroupLoader
        {
            id: navigationGroup
            height: 158
            width: parent.width + 50
            group: (StatusLineApi.isPhoneGroupVisible === true) ? GroupProviderApi.groupStatusLinePhone
                                                                : configuration.prB0Variant ?  0 : GroupProviderApi.groupStatusLineNavigation
        }


    }
}
