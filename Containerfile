# Painted Wall OS: Fedora Kinoite with what Painted Wall needs from the system.
ARG BASE=quay.io/fedora/fedora-kinoite:45@sha256:18132ef3fa7f15fff0840a433caf230a988c3d22835e6778e4949f8d5e9c8af8

# The player's xone fork, built for the base image's kernel.
FROM ${BASE} AS xone
RUN dnf -y install "kernel-devel-$(ls /usr/lib/modules)" gcc make && dnf clean all
COPY vendor/xone /src/xone
RUN make -C "/usr/src/kernels/$(ls /usr/lib/modules)" M=/src/xone modules \
    && mkdir /out && cp /src/xone/*.ko /out/

# The Xbox Wireless Dongle's firmware, from Microsoft's driver package, checked by hash.
FROM ${BASE} AS dongle-firmware
ARG DONGLE_CAB=http://download.windowsupdate.com/c/msdownload/update/driver/drvs/2017/07/1cd6a87c-623f-4407-a52d-c31be49e925c_e19f60808bdcbfbd3c3df6be3e71ffc52e43261e.cab
ARG DONGLE_FIRMWARE_SHA256=48084d9fa53b9bb04358f3bb127b7495dc8f7bb0b3ca1437bd24ef2b6eabdf66
RUN dnf -y install cabextract && dnf clean all \
    && curl -fsSL -o /tmp/driver.cab "${DONGLE_CAB}" \
    && cabextract -F FW_ACC_00U.bin -d /tmp /tmp/driver.cab \
    && echo "${DONGLE_FIRMWARE_SHA256}  /tmp/FW_ACC_00U.bin" | sha256sum -c

FROM ${BASE}
# RPM Fusion: the full FFmpeg and x264 Painted Wall encodes with, and Mesa's H.264/HEVC VA-API driver.
# Gamescope's libraries for Painted Wall's own Gamescope build; distrobox for building it.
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
RUN kernel="$(ls /usr/lib/modules | grep -v xone-staging)" \
    && mkdir -p "/usr/lib/modules/${kernel}/extra/xone" \
    && mv /usr/lib/modules/xone-staging/*.ko "/usr/lib/modules/${kernel}/extra/xone/" \
    && rmdir /usr/lib/modules/xone-staging \
    && depmod -a "${kernel}" \
    && bootc container lint
