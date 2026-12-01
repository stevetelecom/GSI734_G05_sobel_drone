#!/bin/bash
# run.sh : compilation (xvlog, xsc), elaboration (xelab) et simulation (xsim) du prototype complet
# Prerequis : data/image.txt present, Vivado (settings64.sh) charge dans le terminal
set -e
cd "$(dirname "$0")"
rm -rf *.log *.jou *.wdb *.pb xsim.dir resultat_hw.txt
cp ../data/image.txt .

echo "1 - Compilation du RTL (Verilog) ..."
xvlog rtl/axis_fifo.v rtl/dual_port_ram.v rtl/mem_ctrl_a.v rtl/mem_ctrl_b.v rtl/mem_ctrl_c.v rtl/mem_ctrl_d.v rtl/conv_accel.v rtl/wrapper.v

echo "2 - Compilation du banc de test et de la coquille SystemC (SystemVerilog) ..."
xvlog -sv systemc/tb_top.sv systemc/cpu_app.sv

echo "3 - Compilation SystemC ..."
export CPATH="$PWD/systemc:$CPATH"
xsc systemc/cpu_app.cpp
xsc --shared

echo "4 - Elaboration ..."
xelab tb_top -debug all -sv_lib dpi

echo "5 - Simulation ..."
xsim tb_top -R | tee simu_hw.log

cp resultat_hw.txt ../data/resultat_hw.txt
grep CYCLES simu_hw.log > ../data/hw.log
echo "Termine : data/resultat_hw.txt et data/hw.log ecrits"
