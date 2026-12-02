#!/bin/bash
# run.sh : compilation (xvlog, xsc), elaboration (xelab) et simulation (xsim) du prototype complet
# L'application CPU (C++) est liee au testbench SystemVerilog par DPI-C, comme dans les mini-TP : xsc ... -sv_lib dpi
# Prerequis : data/image.txt present, Vivado (settings64.sh) charge dans le terminal
# Formes d'onde (plus lent) : DEBUG_OPT="-debug all" ./hw/run.sh
set -e
DEBUG_OPT="${DEBUG_OPT:-}"
cd "$(dirname "$0")"
rm -rf *.log *.jou *.wdb *.pb xsim.dir resultat_hw.txt
cp ../data/image.txt .

echo "1 - Compilation du RTL (Verilog) ..."
xvlog rtl/axis_fifo.v rtl/dual_port_ram.v rtl/mem_ctrl_a.v rtl/mem_ctrl_b.v rtl/mem_ctrl_c.v rtl/mem_ctrl_d.v rtl/conv_accel.v rtl/wrapper.v

echo "2 - Compilation du banc de test (SystemVerilog) ..."
xvlog -sv systemc/tb_top.sv

echo "3 - Compilation de l'application CPU (C++ avec xsc) ..."
xsc systemc/cpu_app.cpp

echo "4 - Elaboration ..."
xelab tb_top $DEBUG_OPT -sv_lib dpi

echo "5 - Simulation ..."
xsim tb_top -R | tee simu_hw.log

cp resultat_hw.txt ../data/resultat_hw.txt
grep CYCLES simu_hw.log > ../data/hw.log
echo "Termine : data/resultat_hw.txt et data/hw.log ecrits"
