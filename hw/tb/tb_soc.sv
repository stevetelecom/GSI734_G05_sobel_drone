`timescale 1ns/1ps

module tb_soc;
    reg        clk = 0;
    reg        rstn = 0;
    reg        cpu_we = 0;
    reg  [3:0] cpu_waddr = 0;
    reg  [7:0] cpu_wdata = 0;
    reg        start = 0;
    wire       done;
    reg  [1:0] cpu_raddr = 0;
    wire [7:0] cpu_rdata;

    wrapper DUT (
        .clk       (clk),
        .rstn      (rstn),
        .cpu_we    (cpu_we),
        .cpu_waddr (cpu_waddr),
        .cpu_wdata (cpu_wdata),
        .start     (start),
        .done      (done),
        .cpu_raddr (cpu_raddr),
        .cpu_rdata (cpu_rdata)
    );

    // Horloge 300 MHz (periode ~ 3.333 ns)
    always #1.667 clk = ~clk;

    integer w [0:8];
    integer i, t, gx, gy, n, ref_v, erreurs = 0, cycles;

    task run_window;
        begin
            // 1. Calcul de la reference (meme regle que sobel.cpp)
            gx = -w[0] + w[2] - 2*w[3] + 2*w[5] - w[6] + w[8];
            gy = -w[0] - 2*w[1] - w[2] + w[6] + 2*w[7] + w[8];
            n  = gx*gx + gy*gy;
            ref_v = $floor($sqrt($itor(n)));
            if (ref_v > 255) ref_v = 255;

            // 2. Ecriture des 9 pixels dans la RAM d'entree via Controleur A
            for (i = 0; i < 9; i = i + 1) begin
                @(posedge clk);
                cpu_we    <= 1'b1;
                cpu_waddr <= i[3:0];
                cpu_wdata <= w[i][7:0];
            end
            @(posedge clk);
            cpu_we <= 1'b0;

            // 3. Impulsion start (1 cycle)
            @(posedge clk);
            start <= 1'b1;
            @(posedge clk);
            start <= 1'b0;

            // Attendre 1 cycle que done retombe a 0 (spec Membre 1)
            @(posedge clk);
            cycles = 1;

            // 4. Attente du signal done = 1 et comptage des cycles
            while (!done) begin
                @(posedge clk);
                cycles = cycles + 1;
            end

            // 5. Lecture du resultat via Controleur D (2 cycles de latence)
            cpu_raddr <= 2'd0;
            @(posedge clk);
            @(posedge clk);
            #1;

            if (cpu_rdata !== ref_v[7:0]) begin
                erreurs = erreurs + 1;
                $display("ERREUR : lu %0d, attendu %0d", cpu_rdata, ref_v);
            end
        end
    endtask

    initial begin
        // Reset actif bas puis attente de 10 cycles pour la sync interne de axis_fifo
        #20 rstn = 1;
        repeat (10) @(posedge clk);

        // Cas 1 : Exemple de l'enonce (doit donner 255)
        w[0]=27; w[1]=53; w[2]=65; w[3]=27; w[4]=154; w[5]=217; w[6]=29; w[7]=184; w[8]=252;
        run_window;
        $display("Test 1 (enonce -> 255)    : lu %0d, cycles = %0d", cpu_rdata, cycles);

        // Cas 2 : Fenetre uniforme (doit donner 0)
        for (i = 0; i < 9; i = i + 1) w[i] = 100;
        run_window;
        $display("Test 2 (plat -> 0)        : lu %0d, cycles = %0d", cpu_rdata, cycles);

        // Cas 3 : Gradient doux (doit donner 100)
        w[0]=10; w[1]=20; w[2]=35; w[3]=10; w[4]=20; w[5]=35; w[6]=10; w[7]=20; w[8]=35;
        run_window;
        $display("Test 3 (gradient -> 100)  : lu %0d, cycles = %0d", cpu_rdata, cycles);

        // Cas 4 : 100 fenetres aleatoires
        for (t = 0; t < 100; t = t + 1) begin
            for (i = 0; i < 9; i = i + 1) w[i] = $random & 255;
            run_window;
        end

        if (erreurs == 0)
            $display("=== SUCCES : 0 erreur sur tb_soc ===");
        else
            $display("=== ECHEC : %0d ERREUR(S) ===", erreurs);

        $finish;
    end
endmodule
