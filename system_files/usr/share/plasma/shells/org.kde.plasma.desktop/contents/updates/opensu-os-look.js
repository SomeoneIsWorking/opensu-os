// openSU's look on a home made before it was the default, such as one kept from another system.
// Plasma runs this once per user: Saturnian Profile on every desktop, openSU's mark on the launchers,
// and in the task manager openSU pinned first and pins of apps this image lacks dropped.
var wallpaper = "file:///usr/share/wallpapers/SaturnianProfile/";
var launcherIcon = "opensu-os";
var openSUPin = "applications:opensu.desktop";
var launchers = ["org.kde.plasma.kickoff", "org.kde.plasma.kicker", "org.kde.plasma.kickerdash"];
var taskManagers = ["org.kde.plasma.icontasks", "org.kde.plasma.taskmanager"];

function pinInstalled(pin) {
    var prefix = "applications:";
    return pin.indexOf(prefix) !== 0 || applicationExists(pin.substring(prefix.length));
}

desktops().forEach(function (desktop) {
    desktop.wallpaperPlugin = "org.kde.image";
    desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktop.writeConfig("Image", wallpaper);
    desktop.reloadConfig();
});

panels().forEach(function (panel) {
    panel.widgets().forEach(function (widget) {
        widget.currentConfigGroup = ["General"];
        if (launchers.indexOf(widget.type) >= 0) {
            widget.writeConfig("icon", launcherIcon);
            widget.reloadConfig();
        } else if (taskManagers.indexOf(widget.type) >= 0) {
            var stored = widget.readConfig("launchers", "");
            var pins = Array.isArray(stored) ? stored : String(stored).split(",").filter(Boolean);
            // openSU installs itself into the home, so its pin stays before it is installed.
            var kept = pins.filter(function (pin) {
                return pin !== openSUPin && pinInstalled(pin);
            });
            widget.writeConfig("launchers", [openSUPin].concat(kept));
            widget.reloadConfig();
        }
    });
});
