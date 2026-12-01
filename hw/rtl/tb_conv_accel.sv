`timescale 1ns / 1ps

module tb_conv_accel;

    logic       clk;
    logic       rst_n;

    logic [7:0] s_axis_tdata;
    logic       s_axis_tvalid;
    wire        s_axis_tready;
    logic       s_axis_tlast;

    wire  [7:0] m_axis_tdata;
    wire        m_axis_tvalid;
    logic       m_axis_tready;
    wire        m_axis_tlast;

    conv_accel dut (
        .clk           (clk),
        .rst_n         (rst_n),
        .s_axis_tdata  (s_axis_tdata),
        .s_axis_tvalid (s_axis_tvalid),
        .s_axis_tready (s_axis_tready),
        .s_axis_tlast  (s_axis_tlast),
        .m_axis_tdata  (m_axis_tdata),
        .m_axis_tvalid (m_axis_tvalid),
        .m_axis_tready (m_axis_tready),
        .m_axis_tlast  (m_axis_tlast)
    );

    // Horloge 100 MHz pour le testbench (période = 10 ns)
    initial begin
        clk = 1'b0;
        forever #5 clk = ~clk;
    end

    // Tâche d'envoi d'une fenêtre de 9 pixels et mesure des cycles
    task automatic run_one_conv(
        input string       name,
        input logic [7:0]  pixels[0:8],
        input logic [7:0]  expected
    );
        int start_cycle;
        int end_cycle;
        int cycles_count;
        int i;
    begin
        cycles_count = 0;
        start_cycle  = 0;
        end_cycle    = 0;

        // Attendre que le DUT soit prêt à charger
        @(posedge clk);
        while (!s_axis_tready) @(posedge clk);

        for (i = 0; i < 9; i++) begin
            s_axis_tdata  <= pixels[i];
            s_axis_tvalid <= 1'b1;
            s_axis_tlast  <= (i == 8) ? 1'b1 : 1'b0;

            @(posedge clk);
            while (!s_axis_tready) @(posedge clk);

            if (i == 0) begin
                start_cycle = cycles_count;
            end
            cycles_count++;
        end

        s_axis_tvalid <= 1'b0;
        s_axis_tlast  <= 1'b0;
        s_axis_tdata  <= 8'd0;

        // Attendre la sortie valide
        while (!m_axis_tvalid) begin
            @(posedge clk);
            cycles_count++;
        end

        end_cycle = cycles_count;
        m_axis_tready <= 1'b1;

        if (m_axis_tdata === expected) begin
            $display("[PASS] %s | Sortie = %0d (Attendu = %0d) | Cycles = %0d",
                     name, m_axis_tdata, expected, end_cycle - start_cycle);
        end else begin
            $fatal(1, "[FAIL] %s | Sortie = %0d (Attendu = %0d) | Cycles = %0d",
                   name, m_axis_tdata, expected, end_cycle - start_cycle);
        end

        @(posedge clk);
        m_axis_tready <= 1'b0;
    end
    endtask

    logic [7:0] p_enonce[0:8];
    logic [7:0] p_plat[0:8];
    logic [7:0] p_doux[0:8];

    initial begin
        rst_n         = 1'b0;
        s_axis_tdata  = 8'd0;
        s_axis_tvalid = 1'b0;
        s_axis_tlast  = 1'b0;
        m_axis_tready = 1'b0;

        repeat (3) @(posedge clk);
        rst_n = 1'b1;
        repeat (2) @(posedge clk);

        // Test 1 : Exemple de l'énoncé -> 255
        p_enonce[0] = 8'd27;  p_enonce[1] = 8'd53;  p_enonce[2] = 8'd65;
        p_enonce[3] = 8'd27;  p_enonce[4] = 8'd154; p_enonce[5] = 8'd217;
        p_enonce[6] = 8'd29;  p_enonce[7] = 8'd184; p_enonce[8] = 8'd252;
        run_one_conv("Exemple enonce", p_enonce, 8'd255);

        // Test 2 : Image uniforme (120) -> 0
        for (int k = 0; k < 9; k++) p_plat[k] = 8'd120;
        run_one_conv("Zone uniforme", p_plat, 8'd0);

        // Test 3 : Gradient doux (Gx = 4*(40-10) = 120, Gy = 0 -> G = 120)
        p_doux[0] = 8'd10; p_doux[1] = 8'd25; p_doux[2] = 8'd40;
        p_doux[3] = 8'd10; p_doux[4] = 8'd25; p_doux[5] = 8'd40;
        p_doux[6] = 8'd10; p_doux[7] = 8'd25; p_doux[8] = 8'd40;
        run_one_conv("Gradient doux (120)", p_doux, 8'd120);

        $display("=== TOUS LES TESTS UNITAIRES SONT PASSES ===");
        $finish;
    end

endmodule
