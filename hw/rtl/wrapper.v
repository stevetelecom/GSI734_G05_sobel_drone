`timescale 1ns / 1ps

module wrapper (
    input  wire       clk,
    input  wire       rstn,

    // Interface Ecriture CPU (SystemC)
    input  wire       cpu_we,
    input  wire [3:0] cpu_waddr,
    input  wire [7:0] cpu_wdata,

    // Interface Controle CPU (SystemC)
    input  wire       start,
    output wire       done,

    // Interface Lecture CPU (SystemC)
    input  wire [1:0] cpu_raddr,
    output wire [7:0] cpu_rdata
);

    // --- Fils internes RAM d'entree ---
    wire       ram_in_we_a;
    wire [3:0] ram_in_addr_a;
    wire [7:0] ram_in_din_a;
    wire [3:0] ram_in_addr_b;
    wire [7:0] ram_in_dout_b;

    // --- Fils internes RAM de sortie ---
    wire       ram_out_we_a;
    wire [3:0] ram_out_addr_a;
    wire [7:0] ram_out_din_a;
    wire [3:0] ram_out_addr_b;
    wire [7:0] ram_out_dout_b;

    // --- Fils AXI-Stream : Controleur B -> FIFO d'entree ---
    wire [31:0] b_to_fifo_tdata;
    wire        b_to_fifo_tvalid;
    wire        b_to_fifo_tready;
    wire        b_to_fifo_tlast;

    // --- Fils AXI-Stream : FIFO d'entree -> Accelerateur (M4) ---
    wire [31:0] fifo_to_accel_tdata;
    wire        fifo_to_accel_tvalid;
    wire        fifo_to_accel_tready;
    wire        fifo_to_accel_tlast;

    // --- Fils AXI-Stream : Accelerateur (M4) -> FIFO de sortie ---
    wire [31:0] accel_to_fifo_tdata;
    wire        accel_to_fifo_tvalid;
    wire        accel_to_fifo_tready;
    wire        accel_to_fifo_tlast;

    // --- Fils AXI-Stream : FIFO de sortie -> Controleur C ---
    wire [31:0] fifo_to_c_tdata;
    wire        fifo_to_c_tvalid;
    wire        fifo_to_c_tready;
    wire        fifo_to_c_tlast;

    // 1. Controleur A (Ecriture CPU -> RAM d'entree)
    mem_ctrl_a u_ctrl_a (
        .clk       (clk),
        .rstn      (rstn),
        .cpu_we    (cpu_we),
        .cpu_waddr (cpu_waddr),
        .cpu_wdata (cpu_wdata),
        .ram_we    (ram_in_we_a),
        .ram_addr  (ram_in_addr_a),
        .ram_din   (ram_in_din_a)
    );

    // 2. RAM d'entree (Stocke les 9 pixels)
    dual_port_ram #(
        .DATA_WIDTH(8),
        .ADDR_WIDTH(4)
    ) u_ram_in (
        .clk    (clk),
        .we_a   (ram_in_we_a),
        .addr_a (ram_in_addr_a),
        .din_a  (ram_in_din_a),
        .dout_a (),
        .we_b   (1'b0),
        .addr_b (ram_in_addr_b),
        .din_b  (8'd0),
        .dout_b (ram_in_dout_b)
    );

    // 3. Controleur B (RAM d'entree -> FIFO d'entree)
    mem_ctrl_b u_ctrl_b (
        .clk      (clk),
        .rstn     (rstn),
        .start    (start),
        .ram_addr (ram_in_addr_b),
        .ram_dout (ram_in_dout_b),
        .m_tdata  (b_to_fifo_tdata),
        .m_tvalid (b_to_fifo_tvalid),
        .m_tready (b_to_fifo_tready),
        .m_tlast  (b_to_fifo_tlast)
    );

    // 4. FIFO d'entree (Module axis_fifo du cours, largeur 32 bits)
    axis_fifo #(
        .ADDR_WIDTH(4),
        .C_AXIS_TDATA_WIDTH(32)
    ) u_fifo_in (
        .s00_axis_aclk    (clk),
        .s00_axis_aresetn (rstn),
        .s00_axis_tdata   (b_to_fifo_tdata),
        .s00_axis_tstrb   (4'b1111),
        .s00_axis_tvalid  (b_to_fifo_tvalid),
        .s00_axis_tready  (b_to_fifo_tready),
        .s00_axis_tlast   (b_to_fifo_tlast),

        .m00_axis_aclk    (clk),
        .m00_axis_aresetn (rstn),
        .m00_axis_tdata   (fifo_to_accel_tdata),
        .m00_axis_tstrb   (),
        .m00_axis_tvalid  (fifo_to_accel_tvalid),
        .m00_axis_tready  (fifo_to_accel_tready),
        .m00_axis_tlast   (fifo_to_accel_tlast)
    );

    // 5. Accelerateur Sobel (Module du Membre 4)
    conv_accel u_conv_accel (
        .clk      (clk),
        .rstn     (rstn),
        .s_tdata  (fifo_to_accel_tdata),
        .s_tvalid (fifo_to_accel_tvalid),
        .s_tready (fifo_to_accel_tready),
        .s_tlast  (fifo_to_accel_tlast),
        .m_tdata  (accel_to_fifo_tdata),
        .m_tvalid (accel_to_fifo_tvalid),
        .m_tready (accel_to_fifo_tready),
        .m_tlast  (accel_to_fifo_tlast)
    );

    // 6. FIFO de sortie (Module axis_fifo du cours, largeur 32 bits)
    axis_fifo #(
        .ADDR_WIDTH(4),
        .C_AXIS_TDATA_WIDTH(32)
    ) u_fifo_out (
        .s00_axis_aclk    (clk),
        .s00_axis_aresetn (rstn),
        .s00_axis_tdata   (accel_to_fifo_tdata),
        .s00_axis_tstrb   (4'b1111),
        .s00_axis_tvalid  (accel_to_fifo_tvalid),
        .s00_axis_tready  (accel_to_fifo_tready),
        .s00_axis_tlast   (accel_to_fifo_tlast),

        .m00_axis_aclk    (clk),
        .m00_axis_aresetn (rstn),
        .m00_axis_tdata   (fifo_to_c_tdata),
        .m00_axis_tstrb   (),
        .m00_axis_tvalid  (fifo_to_c_tvalid),
        .m00_axis_tready  (fifo_to_c_tready),
        .m00_axis_tlast   (fifo_to_c_tlast)
    );

    // 7. Controleur C (FIFO de sortie -> RAM de sortie)
    mem_ctrl_c u_ctrl_c (
        .clk      (clk),
        .rstn     (rstn),
        .start    (start),
        .s_tdata  (fifo_to_c_tdata),
        .s_tvalid (fifo_to_c_tvalid),
        .s_tready (fifo_to_c_tready),
        .s_tlast  (fifo_to_c_tlast),
        .ram_we   (ram_out_we_a),
        .ram_addr (ram_out_addr_a),
        .ram_din  (ram_out_din_a),
        .done     (done)
    );

    // 8. RAM de sortie (Stocke le resultat calcule)
    dual_port_ram #(
        .DATA_WIDTH(8),
        .ADDR_WIDTH(4)
    ) u_ram_out (
        .clk    (clk),
        .we_a   (ram_out_we_a),
        .addr_a (ram_out_addr_a),
        .din_a  (ram_out_din_a),
        .dout_a (),
        .we_b   (1'b0),
        .addr_b (ram_out_addr_b),
        .din_b  (8'd0),
        .dout_b (ram_out_dout_b)
    );

    // 9. Controleur D (Lecture RAM de sortie -> CPU)
    mem_ctrl_d u_ctrl_d (
        .clk       (clk),
        .rstn      (rstn),
        .cpu_raddr (cpu_raddr),
        .cpu_rdata (cpu_rdata),
        .ram_addr  (ram_out_addr_b),
        .ram_dout  (ram_out_dout_b)
    );

endmodule
