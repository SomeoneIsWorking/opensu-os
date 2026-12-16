// Plasma's default panel, with openSU pinned first in the task manager beside the start button.
loadTemplate("org.kde.plasma.desktop.defaultPanel");

const launchers = [
    "applications:opensu.desktop",
    "applications:systemsettings.desktop",
    "applications:org.kde.discover.desktop",
    "preferred://filemanager",
    "preferred://browser",
];
for (const panel of panels()) {
    for (const tasks of panel.widgets("org.kde.plasma.icontasks")) {
        tasks.currentConfigGroup = ["General"];
        tasks.writeConfig("launchers", launchers);
    }
}

for (const desktop of desktopsForActivity(currentActivity())) {
    desktop.wallpaperPlugin = "org.kde.image";
}
