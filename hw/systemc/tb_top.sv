`timescale 1ns/1ps
// tb_top.sv : horloge ~300 MHz + reset + SoC (RTL) + application CPU (C++ via DPI-C)
module tb_top;
    // fonction C++ de cpu_app.cpp, appelee une fois par periode (front descendant)
    import "DPI-C" function void cpu_step(input int done, input int rdata, input int rstn,
        output int we, output int waddr, output int wdata, output int start, output int raddr, output int fin);

    logic clk = 0, rstn = 0;
    logic cpu_we = 0, start = 0;  logic [3:0] cpu_waddr = 0;  logic [7:0] cpu_wdata = 0;  logic [1:0] cpu_raddr = 0;
    wire done;  wire [7:0] cpu_rdata;
    int o_we, o_waddr, o_wdata, o_start, o_raddr, o_fin;

    always #1.667 clk = ~clk;                       // periode 3,334 ns = 300 MHz
    initial #50 rstn = 1;

    wrapper SOC (.clk(clk), .rstn(rstn), .cpu_we(cpu_we), .cpu_waddr(cpu_waddr), .cpu_wdata(cpu_wdata),
                 .start(start), .done(done), .cpu_raddr(cpu_raddr), .cpu_rdata(cpu_rdata));

    always @(negedge clk) begin                     // le CPU agit au milieu de la periode : pas de course avec le RTL
        cpu_step(done, cpu_rdata, rstn, o_we, o_waddr, o_wdata, o_start, o_raddr, o_fin);
        cpu_we = o_we;  cpu_waddr = o_waddr;  cpu_wdata = o_wdata;  start = o_start;  cpu_raddr = o_raddr;
        if (o_fin != 0) begin $display("[tb_top] fin de la simulation"); $finish; end
    end
    initial begin #5000000; $display("TIMEOUT : cpu_app n a pas termine (5 ms simulees)"); $finish; end   // garde-fou
endmodule
