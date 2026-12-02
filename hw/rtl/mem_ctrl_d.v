`timescale 1ns / 1ps

module mem_ctrl_d (
    input  wire       clk,
    input  wire       rstn,
    input  wire [1:0] cpu_raddr,
    output wire [7:0] cpu_rdata,
    output reg  [3:0] ram_addr,
    input  wire [7:0] ram_dout
);

    always @(posedge clk or negedge rstn) begin
        if (!rstn) begin
            ram_addr <= 4'd0;
        end else begin
            ram_addr <= {2'd0, cpu_raddr};
        end
    end

    assign cpu_rdata = ram_dout;

endmodule
