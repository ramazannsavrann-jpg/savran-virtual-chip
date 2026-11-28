// EXP-AB1 ablation: the hash-1 message-schedule (W) chain of sha256d_miner, cut out on its own.
// Same input stage, same per-stage W window registers and the same W update arithmetic as sha256d_miner.sv.
// Output: for every stage s, the W words the state path of that stage reads (W(t+1) for each round in the stage).
// This is exactly the bus an AsicBoost (BIP 310) design broadcasts from one shared W chain to N midstate lanes,
// so synthesising it alone measures the area that AsicBoost can share. Not a miner by itself.
`default_nettype none

module ha_wchain #(
    parameter integer RPS = 1
) (
    input  wire        clk,
    input  wire [31:0] nonce,
    input  wire [31:0] w2,
    input  wire [31:0] w16,
    input  wire [31:0] w17,
    output wire [60*32-1:0] words   // words[32*k +: 32] = W(k+4), the word round k+3 adds via hkw (k = 0..59);
                                    // round 63's look-ahead word W(64) is unused in the miner (dropped by synthesis), so not output
);
    localparam integer NS = (61 + RPS - 1) / RPS;

    function automatic [31:0] rotr(input [31:0] x, input integer n);
        rotr = (x >> n) | (x << (32 - n));
    endfunction
    function automatic [31:0] bswap(input [31:0] x);
        bswap = {x[7:0], x[15:8], x[23:16], x[31:24]};
    endfunction

    wire [31:0] w3  = bswap(nonce);
    wire [31:0] w18 = (rotr(w16, 17) ^ rotr(w16, 19) ^ (w16 >> 10)) + (rotr(w3, 7) ^ rotr(w3, 18) ^ (w3 >> 3)) + w2;
    reg  [511:0] a_w0;
    always @(posedge clk)
        a_w0 <= {w3, 32'h80000000, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd640,
                 w16, w17, w18};

    wire [511:0] aw [0:NS];
    wire [61*32-1:0] all_words;
    assign words = all_words[60*32-1:0];
    assign aw[0] = a_w0;
    genvar s;
    generate
        for (s = 0; s < NS; s = s + 1) begin : ha
            localparam integer R = (61 - s * RPS) < RPS ? (61 - s * RPS) : RPS;
            reg [511:0] nw;
            reg [31:0] s0w, s1w, wnew;
            reg [R*32-1:0] used;
            integer i;
            always @(*) begin
                nw = aw[s];
                for (i = 0; i < R; i = i + 1) begin
                    used[32*i +: 32] = nw[479:448];
                    s0w  = rotr(nw[479:448], 7) ^ rotr(nw[479:448], 18) ^ (nw[479:448] >> 3);
                    s1w  = rotr(nw[63:32], 17) ^ rotr(nw[63:32], 19) ^ (nw[63:32] >> 10);
                    wnew = nw[511:480] + s0w + nw[223:192] + s1w;
                    nw   = {nw[479:0], wnew};
                end
            end
            reg [511:0] w_q;
            always @(posedge clk) w_q <= nw;
            assign aw[s + 1] = w_q;
            assign all_words[32 * s * RPS +: 32 * R] = used;
        end
    endgenerate
endmodule

`default_nettype wire
