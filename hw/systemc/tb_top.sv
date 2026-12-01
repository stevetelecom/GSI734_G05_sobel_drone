`timescale 1ns/1ps
// tb_top.sv : horloge ~300 MHz + reset + SoC (RTL) + application CPU (SystemC)
module tb_top;
    logic clk = 0, rstn = 0;
    wire cpu_we, start, done, fin;
    wire [3:0] cpu_waddr;  wire [7:0] cpu_wdata, cpu_rdata;  wire [1:0] cpu_raddr;

    always #1.667 clk = ~clk;                       // periode 3,334 ns = 300 MHz
    initial #50 rstn = 1;

    wrapper SOC (.*);                           // ports de meme nom que les signaux ci-dessus
    cpu_app     CPU (.*);                           // module SystemC

    initial begin wait (fin === 1'b1); #20 $finish; end   // SystemC leve 'fin' a la fin du calcul
endmodule
