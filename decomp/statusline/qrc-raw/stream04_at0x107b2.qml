/* ************************************************************************
* Copyright (C) Continental Automotive GmbH 2012
* All rights reserved
*
* The reproduction, transmission or use of this document or its contents is
* not permitted without express written authority.
* Offenders will be liable for damages. All rights, including rights created
* by patent grant or registration of a utility model or design, are reserved.
* ************************************************************************/

import QtQuick 2.0
import UiKit 1.0
import HMIBWEnum 1.0

Item
{
    id: rootItem
    height: parent.height
    width: parent.width

    property bool pressed: false
    property bool buttonPressed: false

    Loader
    {
        id: groupLoader
        height: parent.height
        width: parent.width
        sourceComponent: configuration.prUniverseID === 3 ? dsComponent : defaultComponent
    }

    Component
    {
        id: defaultComponent

        Button {
            id: timeGroupMouseArea
            anchors.fill: parent

            onClicked: if(softkeyController) softkeyController.send(HMIBWEnum.SETTINGS_MENU)
            onPressed: buttonPressed = true
            onReleased: buttonPressed = false

            Image
            {
                id: settingsImage
                anchors.left: parent.left
                anchors.leftMargin: 10
                anchors.verticalCenter: parent.verticalCenter

                source: pressed ? "image://ambiance/PICTOS_click/0038_Setting_Tiny"
                                : "image://ambiance/PICTOS_tactile/0038_Setting_Tiny"
            }

            Item {
                id: lable_item
                width: rootItem.width - settingsImage.width
                height: parent.height
                anchors.left: settingsImage.right
            }

            Label {
                id: settingsLabel

                anchors.centerIn: lable_item
                anchors.horizontalCenterOffset: -6


                font.family: Style.ambiance.specific_statusline_time_value_font_family
                font.pixelSize: Style.ambiance.specific_statusline_time_value_font_size

                horizontalAlignment: Text.AlignHCenter
                color: pressed ? Style.ambiance.specific_statusline_time_value_font_color_down : Style.ambiance.specific_statusline_time_value_font_color_up
                visible: timeGroup.isTimeAvalaible
                text: timeGroup.extension !== "Invalid" ? timeGroup.hours + ":" + timeGroup.minutes : "--:--"

                SequentialAnimation  {
                    running: timeGroup.blinking
                    loops: Animation.Infinite
                    onRunningChanged:
                        if(running === false)
                            settingsLabel.opacity = 1

                    NumberAnimation {
                        target: settingsLabel
                        property: "opacity"
                        from: 1.0
                        to: 0
                        duration: 500
                    }

                    NumberAnimation {
                        target: settingsLabel
                        property: "opacity"
                        from: 1.0
                        to: 0
                        duration: 500
                    }
                }
            }
        }
    }

    Component
    {
        id: dsComponent
        Item
        {
            height: parent.height
            width: parent.width

            Image
            {
                id: settings_image
                anchors.left: parent.left
                anchors.leftMargin: 10
                anchors.verticalCenter: parent.verticalCenter
                source: pressed ? "image://ambiance/PICTOS_click/0038_Setting_Tiny"
                                : "image://ambiance/PICTOS_info/0038_Setting_Tiny"
            }

            Label
            {
                id:settings_label
                anchors.verticalCenter: settings_image.verticalCenter
                anchors.left: settings_image.right
                anchors.leftMargin: 5
                anchors.verticalCenterOffset: 3

                text: timeGroup.extension !== "Invalid" ? timeGroup.hours + ":" + timeGroup.minutes : "--:--"
                font.family: Style.ambiance.specific_statusline_time_value_font_family
                font.pixelSize: Style.ambiance.specific_statusline_time_value_font_size
                color: pressed ? Style.ambiance.specific_statusline_time_value_font_color_up : Style.ambiance.specific_statusline_time_value_font_color_down
                horizontalAlignment: Text.AlignHCenter
                visible: timeGroup.isTimeAvalaible

                SequentialAnimation  {
                    running: timeGroup.blinking
                    loops: Animation.Infinite
                    onRunningChanged:
                        if(running === false)
                            settings_label.opacity = 1

                    NumberAnimation {
                        target: settings_label
                        property: "opacity"
                        from: 1.0
                        to: 0
                        duration: 500
                    }

                    NumberAnimation {
                        target: settings_label
                        property: "opacity"
                        from: 1.0
                        to: 0
                        duration: 500
                    }
                }
            }
        }
    }
}
