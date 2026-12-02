`timescale 1ns/1ps

module tb_image;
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

    // Horloge 300 MHz
    always #1.667 clk = ~clk;

    integer fd_in, fd_out, status;
    integer L, H, r, c, kr, kc, idx;
    integer img [0:127][0:127];
    integer total_cycles = 0;

    initial begin
        #20 rstn = 1;
        repeat (10) @(posedge clk);

        fd_in = $fopen("../../data/image.txt", "r");
        if (fd_in == 0) begin
            $display("INFO : ../../data/image.txt introuvable, test sur image synthetique 8x8.");
            L = 8;
            H = 8;
            for (r = 0; r < H; r = r + 1)
                for (c = 0; c < L; c = c + 1)
                    img[r][c] = (c >= 4) ? 200 : 20;
        end else begin
            status = $fscanf(fd_in, "%d %d", L, H);
            for (r = 0; r < H; r = r + 1)
                for (c = 0; c < L; c = c + 1)
                    status = $fscanf(fd_in, "%d", img[r][c]);
            $fclose(fd_in);
        end

        fd_out = $fopen("resultat_hw.txt", "w");
        $fwrite(fd_out, "%0d %0d\n", L - 2, H - 2);

        // Parcours de toutes les fenetres 3x3 (bords exclus)
        for (r = 1; r < H - 1; r = r + 1) begin
            for (c = 1; c < L - 1; c = c + 1) begin
                idx = 0;
                for (kr = -1; kr <= 1; kr = kr + 1) begin
                    for (kc = -1; kc <= 1; kc = kc + 1) begin
                        @(posedge clk);
                        cpu_we    <= 1'b1;
                        cpu_waddr <= idx[3:0];
                        cpu_wdata <= img[r + kr][c + kc][7:0];
                        idx = idx + 1;
                    end
                end
                @(posedge clk);
                cpu_we <= 1'b0;

                // Lancement du calcul
                @(posedge clk);
                start <= 1'b1;
                @(posedge clk);
                start <= 1'b0;

                // Attendre 1 cycle que done retombe a 0
                @(posedge clk);
                total_cycles = total_cycles + 1;

                while (!done) begin
                    @(posedge clk);
                    total_cycles = total_cycles + 1;
                end

                // Lecture avec 2 cycles de latence
                cpu_raddr <= 2'd0;
                @(posedge clk);
                @(posedge clk);
                #1;

                if (c == L - 2)
                    $fwrite(fd_out, "%0d\n", cpu_rdata);
                else
                    $fwrite(fd_out, "%0d ", cpu_rdata);
            end
        end

        $fclose(fd_out);
        $display("IMAGE TERMINEE (%0dx%0d -> %0dx%0d) en %0d cycles totaux !", L, H, L-2, H-2, total_cycles);
        $finish;
    end
endmodule
