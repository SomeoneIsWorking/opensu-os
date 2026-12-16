# A home kept from another system names a look-and-feel package this image lacks; before startplasma
# applies the look, the name goes from the home so the image's default shows through.
opensu_os_look=$(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)
if [ -n "$opensu_os_look" ] && [ ! -d "/usr/share/plasma/look-and-feel/$opensu_os_look" ] \
    && [ ! -d "${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel/$opensu_os_look" ]; then
    # Not kwriteconfig6 --delete: it writes a `[$d]` mark that hides the default too.
    sed -i '/^LookAndFeelPackage=/d' "${XDG_CONFIG_HOME:-$HOME/.config}/kdeglobals"
fi
unset opensu_os_look
