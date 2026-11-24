/************************************************************************
Copyright (c) Continental AG and subsidiaries 2016
All rights reserved

The reproduction, transmission or use of this document or its contents is
not permitted without express written authority.
Offenders will be liable for damages. All rights, including rights created
by patent grant or registration of a utility model or design, are reserved.
********************************************************************************
*
* %name: Continental
*
* %version: 1.9
*
* %date_modified: 06.08.2015 16:53:24
*
*
* %derived_by: 
* %release: NAC_S3_V5.11_UP_5.0.0
* %full_filespec: PXA NAC_EU_Pixel
*
*******************************************************************************/
import QtQuick 2.0
import QtQuick.Layouts 1.1

import UiKit 1.0

import AAutoApi 1.0

FullscreenContentScreen {
    id: root

    context: "INTERNET_0033"

    // Offline research candidate for the exact WHD layout only.
    readonly property bool nacLabWHD: ScreenInfo.displayCategory === ScreenInfo.WHD
                                      && ScreenInfo.width === 1920 && ScreenInfo.height === 720
    x: nacLabWHD ? 0 : (ScreenInfo.displayCategory === ScreenInfo.WHD ? 320 : 0)
    width: nacLabWHD ? ScreenInfo.width
                    : (ScreenInfo.displayCategory === ScreenInfo.WHD ? ScreenInfo.width - 640 : ScreenInfo.width)
    backgroundImage:  AAutoApi.renderingHandled && !AAutoApi.firstUserExperienceEnabled ? "" : Style.ambiance.primaryScreenBackgroundImageSource
    showBottomBar : false
    showBackButton : false

    Item {
        id: globalcontainer

        anchors.fill: parent

        Item {
            id: internet_3234_Group_AndroidAuto_View

            anchors.fill: parent

            LayerWidget {
                id: layerWidget

                layerMasks: [
                    {
                        x:      0,
                        y:      0,
                        width:  AAutoApi.renderingHandled && !AAutoApi.firstUserExperienceEnabled ? parent.width : 0,
                        height: AAutoApi.renderingHandled && !AAutoApi.firstUserExperienceEnabled ? parent.height : 0
                    }
                ]
            }

            Label {
                id: internet_3252_Label_PromptAAPvideo_notdifusing

                anchors {
                    right: parent.right
                    rightMargin: ScreenInfo.dpiPx(30)
                    bottom: parent.bottom
                    bottomMargin: ScreenInfo.dpiPx(30)
                }
                color: Style.ambiance.color_info
                font {
                    family: Style.prUniverseAmbiance.font1
                    pixelSize: Style.prUniverseAmbiance.fontSize20
                }
                horizontalAlignment: Text.AlignRight
                maximumLineCount: 5
                width: ScreenInfo.dpiPx(655)
                wrapMode: Text.Wrap
                visible: !(AAutoApi.renderingHandled && !AAutoApi.firstUserExperienceEnabled)
                text: (!AAutoApi.renderingHandled)  ? "internet_3252_Label_PromptAAPvideo_notdifusing.index2" : "internet_3252_Label_PromptAAPvideo_notdifusing.index1"
            }
        }
    }
}
