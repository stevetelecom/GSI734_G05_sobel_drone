#!/bin/bash
set -e

cd "$(dirname "$0")"
mkdir -p sim_build
cd sim_build

echo "=== 1. Compilation RTL (Membre 5 + axis_fifo + conv_accel) ==="
xvlog ../rtl/dual_port_ram.v \
      ../rtl/mem_ctrl_a.v \
      ../rtl/mem_ctrl_b.v \
      ../rtl/mem_ctrl_c.v \
      ../rtl/mem_ctrl_d.v \
      ../rtl/axis_fifo.v \
      ../rtl/conv_accel.v \
      ../rtl/wrapper.v

echo "=== 2. Test unitaire wrapper (tb_soc.sv) ==="
xvlog -sv ../tb/tb_soc.sv
xelab -debug typical tb_soc -s sim_soc
xsim sim_soc -runall

echo "=== 3. Test image complete (tb_image.sv) ==="
xvlog -sv ../tb/tb_image.sv
xelab -debug typical tb_image -s sim_image
xsim sim_image -runall

echo "=== Tous les tests Membre 5 sont valides ! ==="
