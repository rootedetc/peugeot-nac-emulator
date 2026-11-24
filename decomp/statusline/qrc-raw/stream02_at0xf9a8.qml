import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0

Item
{
    id: tempGroup
    height: parent.height
    width: parent.width

    Loader
    {
        id: groupLoader

        height: parent.height
        anchors.centerIn: parent
        sourceComponent: configuration.prUniverseID === 3 ? dsComponent : defaultComponent
    }

    function initState(setState)
    {
        state = setState
        console.log("TemperatureGroup::initState setState = " + setState)
    }

    states:[
        State
        {
            name: "SMALL"
            PropertyChanges {target: groupLoader; item.state: tempGroup.state}
        },
        State
        {
            name: "NORMAL"
            PropertyChanges {target: groupLoader; item.state: tempGroup.state}
        }
    ]

    Component
    {
        id: dsComponent
        Item
        {
            width: temperatureExt.width + temperatureUnit.width
            anchors.centerIn: parent
            anchors.verticalCenterOffset: 3
            id: statusBar

            Label
            {
                id: temperatureExt

                maximumLineCount: 1
                font.family: Style.ambiance.specific_statusline_temperature_font_family
                font.pixelSize: Style.ambiance.specific_statusline_temperature_value_font_size
                color: Style.ambiance.specific_statusline_temperature_font_color

                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter

                text: temperatureGroup.tempValue

                visible: temperatureGroup.isAvailable
            }

            Image
            {
                id: statusLineFrostIcon

                anchors.bottom: temperatureUnit.top
                anchors.bottomMargin: ScreenInfo.dpiPx(0)
                anchors.left: temperatureUnit.left
                anchors.leftMargin: ScreenInfo.dpiPx(4)

                source: "image://ambiance/1305_Snow"

                visible: temperatureGroup.isIceWarning
            }


            Label
            {
                id: temperatureUnit

                maximumLineCount: 1
                font.family: Style.ambiance.specific_statusline_temperature_font_family
                font.pixelSize: Style.ambiance.specific_statusline_temperature_unit_font_size
                color: Style.ambiance.specific_statusline_temperature_font_color

                anchors.bottom: temperatureExt.bottom
                anchors.bottomMargin: ScreenInfo.dpiPx(2)
                anchors.left: temperatureExt.right

                translationContext: "HMI_2106"
                text: temperatureGroup.isFahrenheit ? "settings_1144_label_StatusLineTemperatureUnit.Fahrenheit" :
                                                      "settings_1144_label_StatusLineTemperatureUnit.Celsius"

                visible: temperatureGroup.isAvailable
            }

            states:[
                State
                {
                    name: "SMALL"
                    PropertyChanges{target: statusBar; height: ScreenInfo.dpiPx(25)}

                    PropertyChanges{target: temperatureExt; anchors.leftMargin:ScreenInfo.dpiPx(-10)}
                    PropertyChanges{target: temperatureExt; font.pixelSize: ScreenInfo.dpiPx(25)}

                    PropertyChanges{target: statusLineFrostIcon; anchors.bottom: temperatureUnit.bottom}
                    PropertyChanges{target: statusLineFrostIcon; anchors.bottomMargin: ScreenInfo.dpiPx(3)}
                    PropertyChanges{target: statusLineFrostIcon; anchors.left: temperatureUnit.right}
                    PropertyChanges{target: statusLineFrostIcon; anchors.leftMargin: ScreenInfo.dpiPx(2)}

                    PropertyChanges{target: temperatureUnit; anchors.left: temperatureExt.right }
                    PropertyChanges{target: temperatureUnit; font.pixelSize: Style.ambiance.font_size_18}


                },
                State
                {
                    name: "NORMAL"
                }
            ]
        }

    }


    Component
    {
        id: defaultComponent
        Item
        {
            id: statusBar

            width: temperatureExt.width + temperatureUnit.width
            anchors.centerIn: parent


            Label
            {
                id: temperatureExt

                maximumLineCount: 1
                font.family: Style.ambiance.specific_statusline_temperature_font_family
                font.pixelSize: Style.ambiance.specific_statusline_temperature_value_font_size
                color: Style.ambiance.specific_statusline_temperature_font_color

                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                anchors.topMargin: 0

                text: temperatureGroup.tempValue

                visible: temperatureGroup.isAvailable
            }

            Image
            {
                id: statusLineFrostIcon

                anchors.bottom: temperatureUnit.top
                anchors.bottomMargin: SystemInfo.universeName === "Toyota" ? ScreenInfo.dpiPx(0) : ScreenInfo.dpiPx(-4)
                anchors.left: temperatureUnit.left
                anchors.leftMargin: SystemInfo.universeName === "Essentiel" ? ScreenInfo.dpiPx(3) : ScreenInfo.dpiPx(5)

                source: "image://ambiance/1305_Snow"

                visible: temperatureGroup.isIceWarning
            }


            Label
            {
                id: temperatureUnit

                font.family: Style.ambiance.specific_statusline_temperature_font_family
                font.pixelSize: Style.ambiance.specific_statusline_temperature_unit_font_size
                color: Style.ambiance.specific_statusline_temperature_font_color
                maximumLineCount: 1

                anchors.bottom: temperatureExt.bottom
                anchors.bottomMargin: SystemInfo.universeName === "Toyota" ? ScreenInfo.dpiPx(2) : ScreenInfo.dpiPx(4)
                anchors.left: temperatureExt.right

                translationContext: "HMI_2106"
                text: temperatureGroup.isFahrenheit ? "settings_1144_label_StatusLineTemperatureUnit.Fahrenheit" :
                                                      "settings_1144_label_StatusLineTemperatureUnit.Celsius"

                visible: temperatureGroup.isAvailable
            }

            states:[
                State
                {
                    name: "SMALL"
                    PropertyChanges {target: statusBar; height: ScreenInfo.dpiPx(25)}

                    PropertyChanges {target: temperatureExt; font.pixelSize: ScreenInfo.dpiPx(25)}

                    PropertyChanges {target: statusLineFrostIcon; anchors.bottom: temperatureUnit.bottom}
                    PropertyChanges {target: statusLineFrostIcon; anchors.left: temperatureUnit.right}
                    PropertyChanges {target: statusLineFrostIcon; anchors.leftMargin: ScreenInfo.dpiPx(2)}
                    PropertyChanges {
                        target: statusLineFrostIcon
                        anchors.bottomMargin: SystemInfo.universeName === "Toyota" ? ScreenInfo.dpiPx(2) :
                                                SystemInfo.universeName === "GM" ? ScreenInfo.dpiPx(5) : ScreenInfo.dpiPx(6)
                    }

                    PropertyChanges {target: temperatureUnit; font.pixelSize: Style.ambiance.font_size_18}
                    PropertyChanges {
                        target: temperatureUnit
                        anchors.bottomMargin: SystemInfo.universeName === "GM" ? ScreenInfo.dpiPx(1) :
                                                SystemInfo.universeName === "Toyota" ? ScreenInfo.dpiPx(2) : ScreenInfo.dpiPx(4)
                    }
                },
                State
                {
                    name: "NORMAL"
                }
            ]

        }
    }
}
