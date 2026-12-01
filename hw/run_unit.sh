#!/bin/bash
# run_unit.sh [accel|soc|image] : tests 100% Verilog (sans SystemC)
#   accel : accelerateur seul (membre 4)   soc : wrapper, 3 fenetres (membre 5)   image : image.txt complete
set -e
cd "$(dirname "$0")"
case "${1:-soc}" in
  accel) FILES="rtl/conv_accel.v tb/tb_conv_accel.sv"; TOP=tb_conv_accel ;;
  soc)   FILES="rtl/*.v tb/tb_soc.v";                  TOP=tb_soc ;;
  image) FILES="rtl/*.v tb/tb_image.v";                TOP=tb_image; cp ../data/image.txt . ;;
  *) echo "usage: $0 [accel|soc|image]"; exit 1 ;;
esac
rm -rf *.log *.jou *.wdb *.pb xsim.dir
xvlog -sv $FILES
xelab $TOP -debug all
xsim $TOP -R | tee simu_$TOP.log
