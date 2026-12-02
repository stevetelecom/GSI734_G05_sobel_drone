`timescale 1ns / 1ps

module mem_ctrl_a (
    input  wire       clk,
    input  wire       rstn,
    input  wire       cpu_we,
    input  wire [3:0] cpu_waddr,
    input  wire [7:0] cpu_wdata,
    output wire       ram_we,
    output wire [3:0] ram_addr,
    output wire [7:0] ram_din
);

    assign ram_we   = cpu_we;
    assign ram_addr = cpu_waddr;
    assign ram_din  = cpu_wdata;

endmodule
