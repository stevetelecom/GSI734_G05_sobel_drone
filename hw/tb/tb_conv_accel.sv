`timescale 1ns/1ps
// tb_conv_accel.sv : test unitaire de l'accelerateur seul (membre 4).
// Envoie 9 mots AXI-Stream, attend le mot de sortie, compare a la reference calculee ici (meme regle que le C++).
module tb_conv_accel;
    reg clk = 0, rstn = 0;
    reg  [31:0] s_tdata = 0;  reg s_tvalid = 0, s_tlast = 0;  wire s_tready;
    wire [31:0] m_tdata;      wire m_tvalid, m_tlast;  reg m_tready = 1;
    conv_accel DUT (.clk(clk), .rstn(rstn), .s_tdata(s_tdata), .s_tvalid(s_tvalid), .s_tready(s_tready), .s_tlast(s_tlast),
                    .m_tdata(m_tdata), .m_tvalid(m_tvalid), .m_tready(m_tready), .m_tlast(m_tlast));
    always #5 clk = ~clk;

    integer w [0:8];
    integer i, t, gx, gy, n, ref_v, erreurs = 0, cycles;

    task fenetre;                                   // envoie w[0..8], lit le resultat, compare
        begin
            gx = -w[0] + w[2] - 2*w[3] + 2*w[5] - w[6] + w[8];
            gy = -w[0] - 2*w[1] - w[2] + w[6] + 2*w[7] + w[8];
            n  = gx*gx + gy*gy;
            ref_v = $floor($sqrt($itor(n)));  if (ref_v > 255) ref_v = 255;      // meme regle que sobel.cpp
            for (i = 0; i < 9; i = i + 1) begin
                s_tdata <= w[i]; s_tlast <= (i == 8); s_tvalid <= 1;
                @(posedge clk); while (!s_tready) @(posedge clk);                 // handshake : valid et ready
            end
            s_tvalid <= 0; s_tlast <= 0;  cycles = 0;
            while (!m_tvalid) begin @(posedge clk); cycles = cycles + 1; end    // calcul : combien de cycles ?
            if (m_tdata !== ref_v) begin erreurs = erreurs + 1; $display("ERREUR : lu %0d, attendu %0d", m_tdata, ref_v); end
            @(posedge clk); #1;
        end
    endtask

    initial begin
        #50 rstn = 1;  repeat (5) @(posedge clk);
        w[0]=27; w[1]=53; w[2]=65; w[3]=27; w[4]=154; w[5]=217; w[6]=29; w[7]=184; w[8]=252;   // exemple de l'enonce (sature)
        fenetre;  $display("exemple enonce (sature)     : resultat %0d (attendu 255), calcul en %0d cycles", m_tdata, cycles);
        for (i = 0; i < 9; i = i + 1) w[i] = 100;  fenetre;                                    // fenetre plate -> 0 (non sature)
        $display("fenetre plate (non sature)  : resultat %0d (attendu 0), calcul en %0d cycles", m_tdata, cycles);
        w[0]=10; w[1]=20; w[2]=35; w[3]=10; w[4]=20; w[5]=35; w[6]=10; w[7]=20; w[8]=35;       // gradient doux -> 100 (non sature)
        fenetre;  $display("gradient doux (non sature)  : resultat %0d (attendu 100), calcul en %0d cycles", m_tdata, cycles);
        for (t = 0; t < 300; t = t + 1) begin                                                  // 300 fenetres aleatoires
            for (i = 0; i < 9; i = i + 1) w[i] = $random & 255;
            fenetre;
        end
        if (erreurs == 0) $display("TOUS LES TESTS PASSENT"); else $display("%0d ERREUR(S)", erreurs);
        $finish;
    end
endmodule
