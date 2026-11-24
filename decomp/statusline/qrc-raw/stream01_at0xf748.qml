import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0

Item
{
    id: statusBar
    height: 85
    width: temperatureExt.contentWidth > 69 ? 190 : 150
    visible: temperatureGroup.isAvailable
    anchors.centerIn: parent
    anchors.horizontalCenterOffset: temperatureExt.contentWidth > 69 ?  40 : 30

    Item
    {
        id: centerItem

        anchors.centerIn: parent
    }

    Label
    {
        id: temperatureExt
        height: parent.height
        anchors.right: centerItem.left
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 5
        maximumLineCount: 1
        verticalAlignment: Text.AlignBottom
        font.family: Style.ambiance.specific_statusline_temperature_font_family
        font.pixelSize: Style.ambiance.specific_statusline_temperature_value_font_size
        color: Style.ambiance.specific_statusline_temperature_font_color
        text: temperatureGroup.tempValue
        visible: temperatureGroup.isAvailable
    }

    Image  {
        id: statusLineFrostIcon
        anchors.right: temperatureUnit.right
        anchors.rightMargin:0
        anchors.bottom:temperatureUnit.top
        anchors.bottomMargin: -4
        source: "image://ambiance/1305_Snow"
        visible: temperatureGroup.isIceWarning
    }

    Label{
        id: temperatureUnit

        font.family: Style.ambiance.specific_statusline_temperature_font_family
        font.pixelSize: Style.ambiance.font_size_21 //specific_statusline_temperature_unit_font_size
        maximumLineCount: 1
        color: Style.ambiance.specific_statusline_temperature_font_color
        anchors.left: temperatureExt.right
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 11
        translationContext: "HMI_2106"

        text: temperatureGroup.isFahrenheit ? "settings_1144_label_StatusLineTemperatureUnit.Fahrenheit" :
                                              "settings_1144_label_StatusLineTemperatureUnit.Celsius"

        visible: temperatureGroup.isAvailable
    }
}


