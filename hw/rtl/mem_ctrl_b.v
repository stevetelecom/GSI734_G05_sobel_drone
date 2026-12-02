`timescale 1ns / 1ps

module mem_ctrl_b (
    input  wire        clk,
    input  wire        rstn,
    input  wire        start,        // Impulsion de demarrage venant de SystemC

    // Interface Port B de la RAM d'entree (Lecture synchrone, latence 1 cycle)
    output reg  [3:0]  ram_addr,     // Adresse 0 a 8
    input  wire [7:0]  ram_dout,     // Pixel lu (8 bits)

    // Interface Master AXI-Stream vers la FIFO d'entree (32 bits)
    output reg  [31:0] m_tdata,
    output reg         m_tvalid,
    input  wire        m_tready,
    output reg         m_tlast
);

    localparam S_IDLE = 2'd0;
    localparam S_WAIT = 2'd1; // Attente 1 cycle pour que dual_port_ram echantillonne ram_addr
    localparam S_READ = 2'd2; // Capture ram_dout valide et presentation AXI-Stream
    localparam S_SEND = 2'd3; // Attente handshake m_tvalid && m_tready

    reg [1:0] state;
    reg [3:0] count; // Compteur de 0 a 8 pour les 9 pixels

    always @(posedge clk or negedge rstn) begin
        if (!rstn) begin
            state    <= S_IDLE;
            count    <= 4'd0;
            ram_addr <= 4'd0;
            m_tdata  <= 32'd0;
            m_tvalid <= 1'b0;
            m_tlast  <= 1'b0;
        end else begin
            case (state)
                // 1. Attente du signal start
                S_IDLE: begin
                    m_tvalid <= 1'b0;
                    m_tlast  <= 1'b0;
                    if (start) begin
                        count    <= 4'd0;
                        ram_addr <= 4'd0; // Presente la 1ere adresse a la RAM
                        state    <= S_WAIT;
                    end
                end

                // 2. Cycle d'attente pour la lecture synchrone de dual_port_ram
                S_WAIT: begin
                    state <= S_READ;
                end

                // 3. La donnee ram_dout est maintenant stable et valide
                S_READ: begin
                    m_tdata  <= {24'd0, ram_dout}; // Format 32 bits exige par M4
                    m_tvalid <= 1'b1;
                    m_tlast  <= (count == 4'd8) ? 1'b1 : 1'b0; // tlast sur le 9eme pixel
                    state    <= S_SEND;
                end

                // 4. Attente du handshake AXI-Stream (m_tvalid && m_tready)
                S_SEND: begin
                    if (m_tready) begin
                        m_tvalid <= 1'b0;
                        m_tlast  <= 1'b0;
                        if (count == 4'd8) begin
                            // Les 9 pixels ont ete envoyes
                            state <= S_IDLE;
                        end else begin
                            // Passe au pixel suivant
                            count    <= count + 4'd1;
                            ram_addr <= count + 4'd1;
                            state    <= S_WAIT;
                        end
                    end
                end

                default: state <= S_IDLE;
            endcase
        end
    end

endmodule
