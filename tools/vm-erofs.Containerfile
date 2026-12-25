# mkfs.erofs for tools/vm.py.
FROM registry.fedoraproject.org/fedora:45
RUN dnf -y install erofs-utils && dnf clean all
