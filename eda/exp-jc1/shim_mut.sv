module sha256d_miner_jc #(parameter integer RPS = 1) (
    input wire clk, input wire rst_n, input wire run, input wire [31:0] nonce_start,
    input wire [255:0] mid, input wire [255:0] st3, input wire [31:0] w2, input wire [31:0] w16, input wire [31:0] w17,
    output wire found, output wire [31:0] found_nonce, output wire [31:0] h7_out, output wire [31:0] nonce_out, output wire out_valid);
    reg [255:0] s1, s2, s3;
    always @(posedge clk) begin s1 <= st3; s2 <= s1; s3 <= s2; end
    sha256d_miner #(.RPS(RPS)) u (.clk(clk), .rst_n(rst_n), .run(run), .nonce_start(nonce_start), .mid(mid), .st3(s3),
      .w2(w2), .w16(w16), .w17(w17), .found(found), .found_nonce(found_nonce), .h7_out(h7_out), .nonce_out(nonce_out), .out_valid(out_valid));
endmodule
