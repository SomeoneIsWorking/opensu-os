// Plasma's splash screen: the boot splash's own frames (look/splash.py), so its picture carries on until the desktop.
import QtQuick
import QtQuick.Window

Image {
    id: root

    property int stage
    property int frame: 0
    readonly property int frames: 60

    readonly property string theme: "file:///usr/share/plymouth/themes/opensu-os/"

    source: theme + "ground.png"

    Repeater {
        model: root.frames

        Image {
            required property int index

            anchors.centerIn: parent
            // Plymouth draws pixel for pixel.
            width: sourceSize.width / Screen.devicePixelRatio
            height: sourceSize.height / Screen.devicePixelRatio
            source: root.theme + "throbber-" + String(index + 1).padStart(4, "0") + ".png"
            visible: index === root.frame
        }
    }

    Timer {
        interval: 1000 / 30
        repeat: true
        running: true
        onTriggered: root.frame = (root.frame + 1) % root.frames
    }
}
