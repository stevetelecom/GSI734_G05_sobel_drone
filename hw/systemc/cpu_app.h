// cpu_app.h : application CPU (SystemC) du SoC Sobel
#ifndef CPU_APP_H
#define CPU_APP_H
#include "systemc.h"

SC_MODULE(cpu_app)
{
    sc_in<sc_logic>   clk, rstn;
    sc_out<sc_logic>  cpu_we, start, fin;
    sc_out<sc_lv<4> > cpu_waddr;
    sc_out<sc_lv<8> > cpu_wdata;
    sc_out<sc_lv<2> > cpu_raddr;
    sc_in<sc_logic>   done;
    sc_in<sc_lv<8> >  cpu_rdata;

    void run();                                   // le programme (un SC_THREAD)

    SC_CTOR(cpu_app) { SC_THREAD(run); sensitive << clk.neg(); }   // front descendant : pas de course avec le RTL
};
#endif
