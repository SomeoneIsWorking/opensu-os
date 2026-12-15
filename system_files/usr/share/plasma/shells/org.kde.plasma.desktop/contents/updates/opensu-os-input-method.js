// A home kept from another system names Plasma's keyboard as KWin's input method; on this image it
// is openSU's. Plasma runs this once per user; a user's choice of another method stays.
var wayland = ConfigFile("kwinrc", "Wayland");
var method = String(wayland.readEntry("InputMethod") || "");
if (method.indexOf("org.kde.plasma.keyboard") >= 0) {
    wayland.writeEntry("InputMethod", "/usr/share/applications/opensu-input-method.desktop");
}
