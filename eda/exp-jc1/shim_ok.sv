module sha256d_miner_jc #(parameter integer RPS = 1) (
    input wire clk, input wire rst_n, input wire run, input wire [31:0] nonce_start,
    input wire [255:0] mid, input wire [255:0] st3, input wire [31:0] w2, input wire [31:0] w16, input wire [31:0] w17,
    output wire found, output wire [31:0] found_nonce, output wire [31:0] h7_out, output wire [31:0] nonce_out, output wire out_valid);
    sha256d_miner #(.RPS(RPS)) u (.*);
endmodule
