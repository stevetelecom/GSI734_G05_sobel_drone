// cpu_app.sv : declaration Verilog du module SystemC cpu_app (meme nom, memes ports, corps vide)
module cpu_app (
    input  clk, rstn,
    output cpu_we, start, fin,
    output [3:0] cpu_waddr,
    output [7:0] cpu_wdata,
    output [1:0] cpu_raddr,
    input  done,
    input  [7:0] cpu_rdata
);
endmodule
