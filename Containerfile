# openSU OS: Fedora Kinoite with what openSU needs from the system.
ARG BASE=quay.io/fedora/fedora-kinoite:45@sha256:18132ef3fa7f15fff0840a433caf230a988c3d22835e6778e4949f8d5e9c8af8
# OGC's kernel (Bazzite's), as Universal Blue's akmods image of RPMs; tools.image checks its signature.
ARG KERNEL=ghcr.io/ublue-os/akmods:ogc-45-7.3.8-ogc4.1.fc45.x86_64@sha256:2c96fc2a4ffb2d4b307ef37910e12f192aaa33e78268fabb185cc5dc6a8305e1

FROM ${KERNEL} AS kernel

# The player's xone fork, built for OGC's kernel.
FROM ${BASE} AS xone
RUN --mount=type=bind,from=kernel,src=/kernel-rpms,dst=/tmp/kernel-rpms \
    dnf -y install /tmp/kernel-rpms/kernel-devel-[0-9]*.rpm gcc make && dnf clean all
COPY vendor/xone /src/xone
RUN make -C "/usr/src/kernels/$(ls /usr/src/kernels)" M=/src/xone modules \
    && mkdir /out && cp /src/xone/*.ko /out/

# The Xbox Wireless Dongle's firmware, from Microsoft's driver package, checked by hash.
FROM ${BASE} AS dongle-firmware
ARG DONGLE_CAB=http://download.windowsupdate.com/c/msdownload/update/driver/drvs/2017/07/1cd6a87c-623f-4407-a52d-c31be49e925c_e19f60808bdcbfbd3c3df6be3e71ffc52e43261e.cab
ARG DONGLE_FIRMWARE_SHA256=48084d9fa53b9bb04358f3bb127b7495dc8f7bb0b3ca1437bd24ef2b6eabdf66
RUN dnf -y install cabextract && dnf clean all \
    && curl -fsSL -o /tmp/driver.cab "${DONGLE_CAB}" \
    && cabextract -F FW_ACC_00U.bin -d /tmp /tmp/driver.cab \
    && echo "${DONGLE_FIRMWARE_SHA256}  /tmp/FW_ACC_00U.bin" | sha256sum -c

# libfprint from the player's fork (the Ally's FocalTech sensor), built with Fedora's own spec.
FROM ${BASE} AS libfprint
ARG LIBFPRINT_SRPM=https://kojipkgs.fedoraproject.org/packages/libfprint/1.94.100/1.fc45/src/libfprint-1.94.100-1.fc45.src.rpm
ARG LIBFPRINT_SRPM_SHA256=0cabe2506ed45c8b2b60f68497916a5dec8d5ec18beecad4fc608bc6b330cec7
RUN curl -fsSL -o /tmp/libfprint.src.rpm "${LIBFPRINT_SRPM}" \
    && echo "${LIBFPRINT_SRPM_SHA256}  /tmp/libfprint.src.rpm" | sha256sum -c \
    && dnf -y install rpm-build git-core \
    && rpm -i --define "_topdir /build" /tmp/libfprint.src.rpm \
    && dnf -y builddep /build/SPECS/libfprint.spec && dnf clean all
COPY vendor/libfprint /src/libfprint-v1.94.100
RUN tar -czf /build/SOURCES/libfprint-v1.94.100.tar.gz --exclude=.git -C /src libfprint-v1.94.100 \
    && rpmbuild -bb --define "_topdir /build" --define "dist .fc45.opensu" /build/SPECS/libfprint.spec \
    && mkdir /out && cp /build/RPMS/x86_64/libfprint-1.94.100-*.x86_64.rpm /out/

FROM ${BASE}
# OGC's kernel replaces Fedora's; rpm-ostree's kernel-install hook writes its initramfs.
RUN --mount=type=bind,from=kernel,src=/kernel-rpms,dst=/tmp/kernel-rpms \
    rpm -e --nodeps kernel kernel-core kernel-modules kernel-modules-core kernel-modules-extra \
    && rm -rf /usr/lib/modules \
    && dnf -y install /tmp/kernel-rpms/kernel-[0-9]*.rpm /tmp/kernel-rpms/kernel-core-*.rpm \
        /tmp/kernel-rpms/kernel-modules-*.rpm \
    && dnf clean all
# The fork's libfprint in place of Fedora's; sign-in, the lock screen and polkit take a fingerprint.
RUN --mount=type=bind,from=libfprint,src=/out,dst=/tmp/libfprint-rpms \
    dnf -y install /tmp/libfprint-rpms/libfprint-1.94.100-*.rpm \
    && authselect enable-feature with-fingerprint \
    && dnf clean all
# sched_ext schedulers and their loader from Terra, Bazzite's source, checked against Terra's key.
COPY keys/RPM-GPG-KEY-terra45 /tmp/RPM-GPG-KEY-terra45
RUN dnf -y install \
        --repofrompath 'terra,https://repos.fyralabs.com/terra$releasever' \
        --setopt=terra.gpgcheck=1 --setopt=terra.gpgkey=file:///tmp/RPM-GPG-KEY-terra45 \
        scx-scheds scx-tools \
    && dnf clean all && rm /tmp/RPM-GPG-KEY-terra45
# RPM Fusion: the full FFmpeg and x264 openSU encodes with, and Mesa's H.264/HEVC VA-API driver.
# Gamescope's libraries for openSU's own Gamescope build; distrobox for building it.
RUN dnf -y install \
        "https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm" \
        "https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$(rpm -E %fedora).noarch.rpm" \
    && dnf -y swap ffmpeg-free ffmpeg --allowerasing \
    && dnf -y install mesa-va-drivers-freeworld x264-libs \
        wlroots libliftoff libseat xcb-util-errors luajit distrobox \
    && dnf clean all
COPY --from=xone /out/ /usr/lib/modules/xone-staging/
COPY --from=dongle-firmware /tmp/FW_ACC_00U.bin /usr/lib/firmware/xow_dongle.bin
COPY system_files/ /
# scx_loader is wanted from /usr so an /etc kept from another system cannot drop it; /etc/scx_loader.toml picks scx_lavd.
# A machine without its own /etc/hostname is called opensu, not Fedora's default.
RUN kernel="$(ls /usr/lib/modules | grep -v xone-staging)" \
    && mkdir -p "/usr/lib/modules/${kernel}/extra/xone" \
    && mv /usr/lib/modules/xone-staging/*.ko "/usr/lib/modules/${kernel}/extra/xone/" \
    && rmdir /usr/lib/modules/xone-staging \
    && depmod -a "${kernel}" \
    && ln -s ../scx_loader.service /usr/lib/systemd/system/multi-user.target.wants/scx_loader.service \
    && sed -i 's/^DEFAULT_HOSTNAME=.*/DEFAULT_HOSTNAME="opensu"/' /usr/lib/os-release \
    && bootc container lint
