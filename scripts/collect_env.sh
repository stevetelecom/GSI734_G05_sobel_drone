#!/bin/bash
# collect_env.sh : releve les versions de la machine LOCALE (Python, g++, Vivado, SystemC, GPU) -> data/environnement_local.txt
# A lancer apres avoir charge Vivado (source .../settings64.sh). Les valeurs servent a remplir le README.md du prof.
cd "$(dirname "$0")/.."
mkdir -p data
{
  echo "date          : $(date '+%Y-%m-%d %H:%M')"
  echo "systeme       : $(grep PRETTY_NAME /etc/os-release | cut -d'"' -f2)"
  echo "cpu           : $(lscpu | grep 'Model name' | sed 's/.*: *//') ($(nproc) coeurs)"
  echo "python        : $(python3 --version 2>&1)"
  for m in pillow numpy matplotlib; do echo "$m : $(pip3 show $m 2>/dev/null | grep '^Version' || echo 'non installe')"; done
  echo "g++           : $(g++ --version | head -1)"
  echo "vivado        : $(command -v vivado > /dev/null && vivado -version 2>/dev/null | head -1 || echo 'non charge (source settings64.sh)')"
  echo "xsim          : $(command -v xsim > /dev/null && xsim -version 2>/dev/null | head -1 || echo 'non charge')"
  echo "SYSTEMC_HOME  : ${SYSTEMC_HOME:-non defini}"
  [ -n "$SYSTEMC_HOME" ] && grep -h "define SYSTEMC_VERSION" "$SYSTEMC_HOME"/include/sysc/kernel/sc_ver.h 2>/dev/null
  echo "gpu local     : $(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null || echo 'aucun (le GPU est utilise sur Colab)')"
} | tee data/environnement_local.txt
