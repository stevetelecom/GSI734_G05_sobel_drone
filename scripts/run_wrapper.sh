#!/bin/bash
# Compile et simule le wrapper (Membre 5) : tb_soc puis tb_image.
# A lancer depuis n'importe ou : bash scripts/run_wrapper.sh
set -e

cd "$(dirname "$0")"          # -> <repo>/scripts
mkdir -p sim_build
cd sim_build                  # -> <repo>/scripts/sim_build

echo "=== 1. Compilation RTL (Membre 5 + axis_fifo + conv_accel) ==="
xvlog ../../hw/rtl/dual_port_ram.v \
      ../../hw/rtl/mem_ctrl_a.v \
      ../../hw/rtl/mem_ctrl_b.v \
      ../../hw/rtl/mem_ctrl_c.v \
      ../../hw/rtl/mem_ctrl_d.v \
      ../../hw/rtl/axis_fifo.v \
      ../../hw/rtl/conv_accel.v \
      ../../hw/rtl/wrapper.v

echo "=== 2. Test unitaire wrapper (tb_soc.sv) ==="
xvlog -sv ../../hw/tb/tb_soc.sv
xelab -debug typical tb_soc -s sim_soc
xsim sim_soc -runall

echo "=== 3. Test image complete (tb_image.sv) ==="
xvlog -sv ../../hw/tb/tb_image.sv
xelab -debug typical tb_image -s sim_image
xsim sim_image -runall

echo "=== Tous les tests Membre 5 sont valides ! ==="
echo "Resultat : scripts/sim_build/resultat_hw.txt"
