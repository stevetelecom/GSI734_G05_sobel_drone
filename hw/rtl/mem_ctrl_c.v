`timescale 1ns / 1ps

module mem_ctrl_c (
    input  wire        clk,
    input  wire        rstn,
    input  wire        start,
    input  wire [31:0] s_tdata,
    input  wire        s_tvalid,
    output wire        s_tready,
    input  wire        s_tlast,
    output reg         ram_we,
    output reg  [3:0]  ram_addr,
    output reg  [7:0]  ram_din,
    output reg         done
);

    assign s_tready = 1'b1;

    always @(posedge clk or negedge rstn) begin
        if (!rstn) begin
            ram_we   <= 1'b0;
            ram_addr <= 4'd0;
            ram_din  <= 8'd0;
            done     <= 1'b0;
        end else begin
            ram_we <= 1'b0;

            if (start) begin
                done <= 1'b0;
            end

            if (s_tvalid && s_tready) begin
                ram_we   <= 1'b1;
                ram_addr <= 4'd0;
                ram_din  <= s_tdata[7:0];
                done     <= 1'b1;
            end
        end
    end

endmodule
