import QtQuick 2.0
import UiKit 1.0
import InternalAppApi 1.0

Item{

    height: 80
    visible: temperatureGroup.isAvailable
    anchors.left: parent.left
    anchors.leftMargin: 55
    width: 250

    Label
    {
        id: temperatureExt

        height: parent.height
        anchors.horizontalCenter:  parent.horizontalCenter
        anchors.bottom: parent.bottom
        maximumLineCount: 1
        verticalAlignment: Text.AlignBottom
        horizontalAlignment:Text.AlignHCenter
        font.family: Style.ambiance.specific_statusline_temperature_font_family
        font.pixelSize: 56 //Style.ambiance.specific_statusline_temperature_value_font_size
        color: Style.ambiance.specific_statusline_temperature_font_color
        text: temperatureGroup.tempValue
        visible: temperatureGroup.isAvailable
    }

    Image
    {
        id: statusLineFrostIcon

        source: "image://ambiance/1305_Snow"   //PICTOS_tactile/0310_H70Snow_tiny"
        anchors.left: temperatureExt.right
        anchors.leftMargin: 8
        anchors.top: parent.top
        anchors.topMargin: 9
        visible: temperatureGroup.isIceWarning
    }

    Label
    {
        id: temperatureUnit
        height: parent.height
        font.family: Style.ambiance.specific_statusline_temperature_font_family
        font.pixelSize:ScreenInfo.dpiPx(22) //Style.ambiance.specific_statusline_temperature_unit_font_size //28//ScreenInfo.dpiPx(22) //
        maximumLineCount: 1
        verticalAlignment: Text.AlignBottom
        horizontalAlignment:Text.AlignHCenter
        color: Style.ambiance.specific_statusline_temperature_font_color
        translationContext: "HMI_2106"
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 5
        anchors.left:temperatureExt.right

        text: temperatureGroup.isFahrenheit ? "settings_1144_label_StatusLineTemperatureUnit.Fahrenheit" :
                                              "settings_1144_label_StatusLineTemperatureUnit.Celsius"

        visible: temperatureGroup.isAvailable
    }
}
