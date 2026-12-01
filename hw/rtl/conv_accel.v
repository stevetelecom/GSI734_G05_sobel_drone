`timescale 1ns/1ps
// conv_accel.v : accelerateur de convolution - recoit 9 pixels (AXI-Stream, ordre ligne par ligne), calcule
// min(255, floor(sqrt(Gx^2+Gy^2))) et renvoie UN mot. FSM de Moore.
module conv_accel
(
    input  wire        clk, rstn,
    input  wire [31:0] s_tdata,  input  wire s_tvalid, output wire s_tready, input wire s_tlast,
    output reg  [31:0] m_tdata,  output reg  m_tvalid, input  wire m_tready, output wire m_tlast
);
    localparam LOAD = 3'd0, GRAD = 3'd1, SUMSQ = 3'd2, ROOT = 3'd3, OUT = 3'd4;
    reg [2:0] state;
    reg [3:0] cnt;                        // compteur de pixels charges / de bits traites
    reg [7:0] p [0:8];                    // fenetre 3x3
    reg signed [11:0] gx, gy;             // gradients (-1020..+1020)
    reg [21:0] sumsq;                     // Gx^2 + Gy^2
    reg [7:0]  r;                         // racine en construction
    wire [7:0] r_try = r | (8'd1 << cnt[2:0]);   // on essaie de mettre le bit 'cnt' a 1

    assign s_tready = (state == LOAD);
    assign m_tlast  = 1'b1;

    // Gx = -p0 +p2 -2p3 +2p5 -p6 +p8   Gy = -p0 -2p1 -p2 +p6 +2p7 +p8
    wire signed [11:0] gx_c = -$signed({4'd0,p[0]}) + $signed({4'd0,p[2]}) - ($signed({4'd0,p[3]})<<<1)
                              + ($signed({4'd0,p[5]})<<<1) - $signed({4'd0,p[6]}) + $signed({4'd0,p[8]});
    wire signed [11:0] gy_c = -$signed({4'd0,p[0]}) - ($signed({4'd0,p[1]})<<<1) - $signed({4'd0,p[2]})
                              + $signed({4'd0,p[6]}) + ($signed({4'd0,p[7]})<<<1) + $signed({4'd0,p[8]});

    always @(posedge clk) begin
        if (!rstn) begin state <= LOAD; cnt <= 4'd0; m_tvalid <= 1'b0; m_tdata <= 32'd0; end
        else case (state)
            LOAD: if (s_tvalid) begin
                p[cnt] <= s_tdata[7:0];
                if (cnt == 4'd8) begin cnt <= 4'd0; state <= GRAD; end   // 9 mots recus
                else cnt <= cnt + 4'd1;
            end
            GRAD:  begin gx <= gx_c; gy <= gy_c; state <= SUMSQ; end
            SUMSQ: begin
                sumsq <= gx*gx + gy*gy;           // (signe)^2 : toujours positif
                r <= 8'd0; cnt <= 4'd7; state <= ROOT;
            end
            ROOT: begin                          // racine entiere bit a bit : 8 cycles
                if (sumsq >= 22'd65025) begin r <= 8'd255; cnt <= 4'd0; state <= OUT; m_tdata <= 32'd255; m_tvalid <= 1'b1; end // saturation
                else begin
                    if (r_try * r_try <= sumsq) r <= r_try;
                    if (cnt == 4'd0) state <= OUT; else cnt <= cnt - 4'd1;
                    if (cnt == 4'd0) begin m_tdata <= {24'd0, ((r_try*r_try <= sumsq) ? r_try : r)}; m_tvalid <= 1'b1; end
                end
            end
            OUT: if (m_tvalid && m_tready) begin m_tvalid <= 1'b0; state <= LOAD; end
            default: state <= LOAD;
        endcase
    end
endmodule
