# openSU OS: Fedora Kinoite with what openSU needs from the system.
ARG BASE=quay.io/fedora/fedora-kinoite:45@sha256:e06191b68f297de23bd051791a3ade419fc29ee69f36e539d9debf75d2f02bdc
# OGC's kernel (Bazzite's) with the fork's fixes, RPMs built by kernel/Containerfile (`tools.image kernel`).
ARG KERNEL=localhost/opensu-os-kernel:7.3.8-ogc4.1.opensu5

FROM ${KERNEL} AS kernel

# The player's xone fork, built for the kernel.
FROM ${BASE} AS xone
RUN --mount=type=bind,from=kernel,src=/kernel-rpms,dst=/tmp/kernel-rpms \
    --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install /tmp/kernel-rpms/kernel-devel-[0-9]*.rpm gcc make
COPY vendor/xone /src/xone
RUN make -C "/usr/src/kernels/$(ls /usr/src/kernels)" M=/src/xone modules \
    && mkdir /out && cp /src/xone/*.ko /out/

# The Xbox Wireless Dongles' firmware, from Microsoft's driver packages, by the fork's own script (it checks each by hash).
FROM ${BASE} AS dongle-firmware
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install cabextract
COPY vendor/xone/install/firmware.sh /tmp/firmware.sh
WORKDIR /tmp/firmware
RUN /tmp/firmware.sh --skip-disclaimer

# libfprint from the player's fork (the Ally's FocalTech sensor), built with Fedora's own spec.
FROM ${BASE} AS libfprint
ARG LIBFPRINT_SRPM=https://kojipkgs.fedoraproject.org/packages/libfprint/1.94.100/1.fc45/src/libfprint-1.94.100-1.fc45.src.rpm
ARG LIBFPRINT_SRPM_SHA256=0cabe2506ed45c8b2b60f68497916a5dec8d5ec18beecad4fc608bc6b330cec7
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    curl -fsSL -o /tmp/libfprint.src.rpm "${LIBFPRINT_SRPM}" \
    && echo "${LIBFPRINT_SRPM_SHA256}  /tmp/libfprint.src.rpm" | sha256sum -c \
    && dnf -y --setopt=keepcache=True install rpm-build git-core \
    && rpm -i --define "_topdir /build" /tmp/libfprint.src.rpm \
    && dnf -y --setopt=keepcache=True builddep /build/SPECS/libfprint.spec
COPY vendor/libfprint /src/libfprint-v1.94.100
RUN tar -czf /build/SOURCES/libfprint-v1.94.100.tar.gz --exclude=.git -C /src libfprint-v1.94.100 \
    && rpmbuild -bb --define "_topdir /build" --define "dist .fc45.opensu" /build/SPECS/libfprint.spec \
    && mkdir /out && cp /build/RPMS/x86_64/libfprint-1.94.100-*.x86_64.rpm /out/

# openSU's on-screen keyboard as KWin's input method, and its pad service with the service's unit and
# udev rule, built from openSU pinned by revision with the lucent and gpu2d revisions openSU pins.
FROM ${BASE} AS input-method
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install clang cmake ninja-build pkgconf-pkg-config git-core glslc ccache \
        harfbuzz-devel libpng-devel fontconfig-devel libX11-devel \
        json-devel fmt-devel libxkbcommon-devel wayland-devel wayland-protocols-devel systemd-devel \
    && dnf -y --setopt=keepcache=True builddep SDL3 SDL3_ttf SDL3_image
# Only the pins and the third-party build first, so an openSU bump keeps the fetched pins and the SDL build.
COPY vendor/opensu/tools/check/pins.py /src/opensu/tools/check/pins.py
COPY vendor/opensu/cmake/ThirdParty.cmake /src/opensu/cmake/ThirdParty.cmake
COPY vendor/opensu/cmake/thirdparty /src/opensu/cmake/thirdparty
RUN for pin in LUCENT GPU2D; do \
        set -- $(python3 -I -c "import sys; sys.path.insert(0, '/src/opensu/tools/check'); import pins; p = pins.${pin}; print(p.name, p.url, p.commit)") \
        && git init -q "/src/$1" && git -C "/src/$1" fetch -q --depth 1 "$2" "$3" \
        && git -C "/src/$1" checkout -q FETCH_HEAD || exit 1; \
    done
ARG JOBS=
# openSU's SDL fork, whose GPU API gives the keyboard panel a transparent Wayland window.
RUN cmake -S /src/opensu/cmake/thirdparty -B /sdl-build -G Ninja -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_INSTALL_PREFIX=/thirdparty -DOPENSU_THIRDPARTY_COMPONENT=SDL \
        -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
    && cmake --build /sdl-build -j "${JOBS:-$(nproc)}" \
    && cmake --install /sdl-build
COPY vendor/opensu /src/opensu
# ccache in a cache mount: an openSU bump recompiles only the files it changed.
RUN --mount=type=cache,target=/ccache \
    export CCACHE_DIR=/ccache CCACHE_MAXSIZE=5G \
    && cmake -S /src/opensu -B /build -G Ninja -DCMAKE_BUILD_TYPE=Release -DOPENSU_PRODUCT=os \
        -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_INSTALL_PREFIX=/usr \
        -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
        -DCMAKE_PREFIX_PATH=/thirdparty -DLUCENT_ROOT=/src/lucent -DGPU2D_ROOT=/src/gpu2d \
        -DLUCENT_BUILD_TESTS=OFF -DGPU2D_BUILD_TESTS=OFF \
    && grep -q 'CMAKE_CXX_COMPILER_ID "Clang"' /build/CMakeFiles/*/CMakeCXXCompiler.cmake \
    && cmake --build /build --target opensu-input-method opensu-pads -j "${JOBS:-$(nproc)}" \
    && DESTDIR=/out cmake --install /build \
    && mkdir -p /out/usr/share \
    && cp -r /src/opensu/assets /out/usr/share/opensu

# The look's colour scheme, from openSU's dark theme over Breeze Dark's, and its wallpapers, pinned by hash.
FROM ${BASE} AS look
COPY look/generate.py look/wallpapers.json /src/
COPY vendor/opensu/assets/interface-themes/glass-dark/theme.json /src/theme.json
RUN python3 /src/generate.py --theme /src/theme.json --wallpapers /src/wallpapers.json \
        --breeze-dark /usr/share/color-schemes/BreezeDark.colors --out /out

# Plymouth's theme for boot and shutdown, on its own so the look's changes never reach the kernel's layer.
FROM ${BASE} AS splash
COPY look/splash.py /src/
COPY vendor/opensu/assets/interface-themes/glass-dark/theme.json /src/theme.json
RUN python3 /src/splash.py --theme /src/theme.json --dialogs /usr/share/plymouth/themes/spinner --out /out

# The start's own menu and Repair page.
FROM ${BASE} AS start-screen
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install clang cmake ninja-build pkgconf-pkg-config qrencode-devel
COPY start-screen /src/start-screen
RUN cmake -S /src/start-screen -B /build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=clang++ \
        -DCMAKE_INSTALL_PREFIX=/usr \
    && cmake --build /build && DESTDIR=/out cmake --install /build

FROM ${BASE}
# sched_ext schedulers and their loader from Terra, Bazzite's source, checked against Terra's key.
COPY keys/RPM-GPG-KEY-terra45 /tmp/RPM-GPG-KEY-terra45
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install \
        --repofrompath 'terra,https://repos.fyralabs.com/terra$releasever' \
        --setopt=terra.gpgcheck=1 --setopt=terra.gpgkey=file:///tmp/RPM-GPG-KEY-terra45 \
        scx-scheds scx-tools \
    && rm /tmp/RPM-GPG-KEY-terra45
# RPM Fusion: the full FFmpeg and x264 openSU encodes with, and Mesa's H.264/HEVC VA-API driver.
# Gamescope's libraries for openSU's own Gamescope build; distrobox for building it.
# WebKitGTK for openSU's own browser.
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install \
        "https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm" \
        "https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$(rpm -E %fedora).noarch.rpm" \
    && dnf -y --setopt=keepcache=True swap ffmpeg-free ffmpeg --allowerasing \
    && dnf -y --setopt=keepcache=True install mesa-va-drivers-freeworld x264-libs \
        wlroots libliftoff libseat xcb-util-errors luajit distrobox webkit2gtk4.1
# 32-bit libraries for 32-bit games and Steam's 32-bit reaper: the x86-32 half of what Steam's
# RPM Fusion package requires, without Steam.
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install --setopt=install_weak_deps=False \
        'glibc(x86-32)' 'libstdc++(x86-32)' 'libgcc(x86-32)' 'libatomic(x86-32)' 'libnsl(x86-32)' \
        'mesa-dri-drivers(x86-32)' 'mesa-vulkan-drivers(x86-32)' 'mesa-libGL(x86-32)' \
        'mesa-libEGL(x86-32)' 'libglvnd-glx(x86-32)' 'vulkan-loader(x86-32)' 'libdrm(x86-32)' \
        'libva(x86-32)' 'libvdpau(x86-32)' 'SDL3(x86-32)' 'openal-soft(x86-32)' \
        'pipewire-libs(x86-32)' 'pulseaudio-libs(x86-32)' 'NetworkManager-libnm(x86-32)' \
        'nss(x86-32)' 'fontconfig(x86-32)' 'bzip2-libs(x86-32)' 'libICE(x86-32)' \
        'libXext(x86-32)' 'libXinerama(x86-32)' 'libXtst(x86-32)'
# The fork's libfprint in place of Fedora's; sign-in, the lock screen and polkit take a fingerprint.
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    --mount=type=bind,from=libfprint,src=/out,dst=/tmp/libfprint-rpms \
    dnf -y --setopt=keepcache=True install /tmp/libfprint-rpms/libfprint-1.94.100-*.rpm \
    && authselect enable-feature with-fingerprint
# Before the kernel, whose initramfs takes the default theme in.
COPY --from=splash /out/ /
RUN sed -i 's/^Theme=.*/Theme=opensu-os/' /usr/share/plymouth/plymouthd.defaults \
    && [ "$(plymouth-set-default-theme)" = opensu-os ]
# What the initramfs carries of the image's own.
COPY system_files/usr/lib/dracut/ /usr/lib/dracut/
COPY system_files/usr/lib/systemd/system-generators/ /usr/lib/systemd/system-generators/
COPY system_files/usr/libexec/opensu-os/way-in /usr/libexec/opensu-os/way-in
COPY system_files/usr/lib/systemd/system/opensu-os-way-in.service /usr/lib/systemd/system/opensu-os-way-in.service
COPY system_files/usr/lib/systemd/system/opensu-os-start-menu.service /usr/lib/systemd/system/opensu-os-start-menu.service
COPY --from=start-screen /out/ /
COPY way-in/ /tmp/way-in/
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    dnf -y --setopt=keepcache=True install busybox qrencode-libs \
    && mkdir -p /usr/lib/opensu-os && /tmp/way-in/make-tree /usr/lib/opensu-os/way-in.tar && rm -r /tmp/way-in
# The kernel replaces Fedora's; rpm-ostree's kernel-install hook writes its initramfs. Last of the packages,
# since it changes most often: a kernel bump reinstalls only this layer.
RUN --mount=type=cache,target=/var/cache/libdnf5,sharing=locked \
    --mount=type=bind,from=kernel,src=/kernel-rpms,dst=/tmp/kernel-rpms \
    rpm -e --nodeps kernel kernel-core kernel-modules kernel-modules-core kernel-modules-extra \
    && rm -rf /usr/lib/modules \
    && dnf -y --setopt=keepcache=True install /tmp/kernel-rpms/kernel-[0-9]*.rpm \
        /tmp/kernel-rpms/kernel-core-*.rpm /tmp/kernel-rpms/kernel-modules-*.rpm
COPY --from=xone /out/ /usr/lib/modules/xone-staging/
COPY --from=input-method /out/ /
COPY --from=dongle-firmware /usr/lib/firmware/xone_dongle_*.bin /usr/lib/firmware/
# The fork's udev rule (the signed-in user pairs and powers controllers off) and its pairing shortcut.
COPY vendor/xone/install/udev.rules /usr/lib/udev/rules.d/70-xone.rules
COPY --chmod=0755 vendor/xone/pairing/xone-pair.sh /usr/bin/xone-pair
COPY vendor/xone/pairing/xone-pair.desktop /usr/share/applications/xone-pair.desktop
COPY system_files/ /
# openSU's root helper, of the openSU this image is built with, for the machine's administrators.
COPY --chmod=0755 vendor/opensu/packaging/opensu-root-helper.sh /usr/libexec/opensu-root-helper
RUN echo '%wheel ALL=(root) NOPASSWD: /usr/libexec/opensu-root-helper' >/etc/sudoers.d/zz-opensu-image-helper \
    && chmod 0440 /etc/sudoers.d/zz-opensu-image-helper && visudo -cf /etc/sudoers.d/zz-opensu-image-helper
# openSU's look: its look-and-feel package, colour scheme, wallpaper and the launcher's mark.
COPY --from=look /out/ /
COPY look/org.opensu.os.desktop /usr/share/plasma/look-and-feel/org.opensu.os.desktop
COPY look/start-button.svg /usr/share/icons/hicolor/scalable/apps/opensu-os.svg
# scx_loader is wanted from /usr so an /etc kept from another system cannot drop it; /etc/scx_loader.toml picks scx_lavd.
# A machine without its own /etc/hostname is called opensu, not Fedora's default.
# The hicolor cache is rebuilt so the launcher finds the mark.
# plasmalogin's sessions run the splash's yield, after pam_selinux since the login manager's own domain may start no unit.
RUN kernel="$(ls /usr/lib/modules | grep -v xone-staging)" \
    && mkdir -p "/usr/lib/modules/${kernel}/extra/xone" \
    && mv /usr/lib/modules/xone-staging/*.ko "/usr/lib/modules/${kernel}/extra/xone/" \
    && rmdir /usr/lib/modules/xone-staging \
    && depmod -a "${kernel}" \
    && ln -s ../scx_loader.service /usr/lib/systemd/system/multi-user.target.wants/scx_loader.service \
    && gtk-update-icon-cache -f /usr/share/icons/hicolor \
    && line='session     optional      pam_exec.so quiet type=open_session /usr/libexec/opensu-os/splash yield' \
    && sed -i "/pam_selinux.so open/a ${line}" /usr/lib/pam.d/plasmalogin /usr/lib/pam.d/plasmalogin-autologin \
    && sed -i "0,/^session/s||${line}\nsession|" /usr/lib/pam.d/plasmalogin-greeter \
    && [ "$(grep -l 'splash yield' /usr/lib/pam.d/plasmalogin* | wc -l)" = 3 ] \
    && sed -i 's/^DEFAULT_HOSTNAME=.*/DEFAULT_HOSTNAME="opensu"/' /usr/lib/os-release \
    && bootc container lint
