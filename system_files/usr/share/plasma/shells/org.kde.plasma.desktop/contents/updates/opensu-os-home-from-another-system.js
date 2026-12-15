// A home kept from another system (Bazzite) names that system's look: its launcher icon and pins
// of apps it shipped. Plasma runs this once per user; on this image they go back to its own.
var imageLauncherIcon = "start-here";
var launchers = ["org.kde.plasma.kickoff", "org.kde.plasma.kicker", "org.kde.plasma.kickerdash"];
var taskManagers = ["org.kde.plasma.icontasks", "org.kde.plasma.taskmanager"];

function lookInstalled(id) {
    return fileExists("/usr/share/plasma/look-and-feel/" + id) ||
        fileExists(userDataPath("data", "plasma/look-and-feel/" + id));
}

function pinInstalled(pin) {
    var prefix = "applications:";
    return pin.indexOf(prefix) !== 0 || applicationExists(pin.substring(prefix.length));
}

var look = ConfigFile("kdeglobals", "KDE").readEntry("LookAndFeelPackage");
if (look && !lookInstalled(String(look))) {
    panels().forEach(function (panel) {
        panel.widgets().forEach(function (widget) {
            widget.currentConfigGroup = ["General"];
            if (launchers.indexOf(widget.type) >= 0) {
                widget.writeConfig("icon", imageLauncherIcon);
                widget.reloadConfig();
            } else if (taskManagers.indexOf(widget.type) >= 0) {
                var stored = widget.readConfig("launchers", "");
                var pins = Array.isArray(stored) ? stored : String(stored).split(",").filter(Boolean);
                var kept = pins.filter(pinInstalled);
                if (kept.length !== pins.length) {
                    widget.writeConfig("launchers", kept);
                    widget.reloadConfig();
                }
            }
        });
    });
}
