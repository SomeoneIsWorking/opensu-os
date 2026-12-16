# A home kept from another system (Bazzite), set right before startplasma applies the look.

# A look-and-feel package this image lacks goes from the home, so the image's default shows through.
opensu_os_look=$(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)
if [ -n "$opensu_os_look" ] && [ ! -d "/usr/share/plasma/look-and-feel/$opensu_os_look" ] \
    && [ ! -d "${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel/$opensu_os_look" ]; then
    # Not kwriteconfig6 --delete: it writes a `[$d]` mark that hides the default too.
    sed -i '/^LookAndFeelPackage=/d' "${XDG_CONFIG_HOME:-$HOME/.config}/kdeglobals"
fi

# Bazzite's Return to Gaming Mode runs a program this image lacks; once openSU has installed its
# Switch to Gaming Mode entry, a link to that entry takes the shortcut's place.
opensu_os_return="$(xdg-user-dir DESKTOP)/Return.desktop"
opensu_os_switch=/usr/local/share/applications/opensu-switch-to-session.desktop
if [ -f "$opensu_os_return" ] && [ -f "$opensu_os_switch" ] && [ ! -e /usr/bin/return-to-gamemode ] \
    && grep -q '^Exec=/usr/bin/return-to-gamemode' "$opensu_os_return"; then
    ln -sf "$opensu_os_switch" "$(dirname "$opensu_os_return")/opensu-switch-to-session.desktop"
    rm "$opensu_os_return"
fi
unset opensu_os_look opensu_os_return opensu_os_switch
