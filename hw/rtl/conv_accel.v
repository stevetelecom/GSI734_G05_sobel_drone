`timescale 1ns / 1ps

module conv_accel (
    input  wire       clk,
    input  wire       rst_n,

    input  wire [7:0] s_axis_tdata,
    input  wire       s_axis_tvalid,
    output wire       s_axis_tready,
    input  wire       s_axis_tlast,

    output reg  [7:0] m_axis_tdata,
    output wire       m_axis_tvalid,
    input  wire       m_axis_tready,
    output wire       m_axis_tlast
);

    localparam [1:0] S_LOAD = 2'd0,
                     S_GRAD = 2'd1,
                     S_SQRT = 2'd2,
                     S_OUT  = 2'd3;

    reg [1:0] state;
    reg [3:0] load_cnt;
    reg [7:0] win [0:8];

    wire signed [11:0] p00 = {4'd0, win[0]};
    wire signed [11:0] p01 = {4'd0, win[1]};
    wire signed [11:0] p02 = {4'd0, win[2]};
    wire signed [11:0] p10 = {4'd0, win[3]};
    wire signed [11:0] p12 = {4'd0, win[5]};
    wire signed [11:0] p20 = {4'd0, win[6]};
    wire signed [11:0] p21 = {4'd0, win[7]};
    wire signed [11:0] p22 = {4'd0, win[8]};

    wire signed [11:0] gx_comb = (p02 - p00) + ((p12 - p10) <<< 1) + (p22 - p20);
    wire signed [11:0] gy_comb = (p20 + (p21 <<< 1) + p22) - (p00 + (p01 <<< 1) + p02);

    wire [21:0] gx_sq = gx_comb * gx_comb;
    wire [21:0] gy_sq = gy_comb * gy_comb;
    wire [21:0] norm_sq_comb = gx_sq + gy_sq;

    reg [21:0] rad;
    reg [7:0]  root_acc;
    reg [3:0]  bit_idx;

    wire [7:0]  cand_root = root_acc | (8'd1 << bit_idx);
    wire [15:0] cand_sq   = cand_root * cand_root;

    assign s_axis_tready = (state == S_LOAD);
    assign m_axis_tvalid = (state == S_OUT);
    assign m_axis_tlast  = (state == S_OUT);

    integer i;

    always @(posedge clk) begin
        if (!rst_n) begin
            state        <= S_LOAD;
            load_cnt     <= 4'd0;
            m_axis_tdata <= 8'd0;
            rad          <= 22'd0;
            root_acc     <= 8'd0;
            bit_idx      <= 4'd0;
            for (i = 0; i < 9; i = i + 1)
                win[i] <= 8'd0;
        end else begin
            case (state)
                S_LOAD: begin
                    if (s_axis_tvalid && s_axis_tready) begin
                        win[load_cnt] <= s_axis_tdata;
                        if (load_cnt == 4'd8) begin
                            load_cnt <= 4'd0;
                            state    <= S_GRAD;
                        end else begin
                            load_cnt <= load_cnt + 4'd1;
                        end
                    end
                end

                S_GRAD: begin
                    if (norm_sq_comb >= 22'd65025) begin
                        m_axis_tdata <= 8'd255;
                        state        <= S_OUT;
                    end else begin
                        rad      <= norm_sq_comb;
                        root_acc <= 8'd0;
                        bit_idx  <= 4'd7;
                        state    <= S_SQRT;
                    end
                end

                S_SQRT: begin
                    if ({6'd0, cand_sq} <= rad) begin
                        root_acc <= cand_root;
                    end
                    if (bit_idx == 4'd0) begin
                        m_axis_tdata <= ({6'd0, cand_sq} <= rad) ? cand_root : root_acc;
                        state        <= S_OUT;
                    end else begin
                        bit_idx <= bit_idx - 4'd1;
                    end
                end

                S_OUT: begin
                    if (m_axis_tvalid && m_axis_tready) begin
                        state <= S_LOAD;
                    end
                end

                default: state <= S_LOAD;
            endcase
        end
    end

endmodule
