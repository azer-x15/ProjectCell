#!/bin/bash
# Runs only OAI's own asn1c + simde installers (packages were installed via apt beforehand)
cd /opt/cell/openairinterface5g; source oaienv; source cmake_targets/tools/build_helper
SUDO=""; INSTALLER="apt-get"; export NEEDRESTART_MODE=l DEBIAN_FRONTEND=noninteractive
[ -x /opt/asn1c/bin/asn1c ] || ( install_asn1c_from_source )
[ -d /usr/include/simde ] || ( install_simde_from_source )
