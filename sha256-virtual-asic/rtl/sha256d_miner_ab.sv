// EXP-AB1 step 2: SAVRAN Miner Core with AsicBoost (BIP 310 version rolling), N lanes.
// N header versions -> N midstates, but the same block-2 words (merkle tail, time, bits, nonce), so hash 1's
// message schedule (W chain) is computed ONCE and read by N state lanes. Hash 2 runs per lane.
// Every lane uses the unchanged sha256_rounds_m from sha256d_miner.sv; its w_out is left unconnected, so synthesis
// removes the lane's own W update and the lane reads the shared registered window aw[s] instead.
// Compile together with sha256d_miner.sv (it defines sha256_rounds_m).
// JOB PROTOCOL as sha256d_miner: inputs change only while run = 0. Outputs: one nonce per clock, N H7 values.
// found[l] = CANDIDATE for lane l (H7 == 0, valid only for target < 2^224, ADR-007); host re-checks.
`default_nettype none

module sha256d_miner_ab #(
    parameter integer N   = 4,  // lanes (header versions) sharing one hash-1 W chain
    parameter integer RPS = 1
) (
    input  wire           clk,
    input  wire           rst_n,
    input  wire           run,
    input  wire [31:0]    nonce_start,
    input  wire [N*256-1:0] mid,   // lane l: mid[256*l +: 256]
    input  wire [N*256-1:0] st3,   // lane l: state after rounds 0..2 of block 2
    input  wire [31:0]    w2,
    input  wire [31:0]    w16,
    input  wire [31:0]    w17,
    output reg  [N-1:0]   found,
    output reg  [N*32-1:0] h7_out,
    output reg  [31:0]    nonce_out,
    output reg            out_valid
);
    localparam integer NS  = (61 + RPS - 1) / RPS;
    localparam integer LAT = 2 * NS + 3;

    function automatic [31:0] rotr(input [31:0] x, input integer n);
        rotr = (x >> n) | (x << (32 - n));
    endfunction
    function automatic [31:0] bswap(input [31:0] x);
        bswap = {x[7:0], x[15:8], x[23:16], x[31:24]};
    endfunction

    // shared: nonce counter and fill
    reg [31:0] nonce;
    reg [6:0]  fill;
    always @(posedge clk) begin
        if (!rst_n || !run) begin nonce <= nonce_start; fill <= 7'd0; end
        else begin nonce <= nonce + 32'd1; if (fill != 7'd127) fill <= fill + 7'd1; end
    end

    // shared: hash-1 W chain input stage
    wire [31:0] w3  = bswap(nonce);
    wire [31:0] w18 = (rotr(w16, 17) ^ rotr(w16, 19) ^ (w16 >> 10)) + (rotr(w3, 7) ^ rotr(w3, 18) ^ (w3 >> 3)) + w2;
    reg  [511:0] a_w0;
    always @(posedge clk)
        a_w0 <= {w3, 32'h80000000, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd640,
                 w16, w17, w18};

    // shared: hash-1 W chain stages (instance 0 of the round module carries it; its state part is unused)
    wire [511:0] aw [0:NS];
    assign aw[0] = a_w0;
    genvar s, l;
    generate
        for (s = 0; s < NS; s = s + 1) begin : wc
            wire [511:0] nw; wire [255:0] nst_unused; wire [31:0] nhk_unused;
            reg  [511:0] w_q;
            sha256_rounds_m #(.R((61 - s * RPS) < RPS ? (61 - s * RPS) : RPS), .START(3 + s * RPS)) r (
                .st_in(256'd0), .w_in(aw[s]), .hkw_in(32'd0), .st_out(nst_unused), .w_out(nw), .hkw_out(nhk_unused));
            always @(posedge clk) w_q <= nw;
            assign aw[s + 1] = w_q;
        end
    endgenerate

    // per lane: hash-1 state chain, middle stage, hash 2, H7
    wire [31:0] lane_h7 [0:N-1];
    generate
        for (l = 0; l < N; l = l + 1) begin : lane
            wire [255:0] my_mid = mid[256 * l +: 256];
            wire [255:0] my_st3 = st3[256 * l +: 256];
            reg  [255:0] a_st0;
            reg  [31:0]  a_hk0;
            always @(posedge clk) begin
                a_st0 <= my_st3;
                a_hk0 <= my_st3[31:0] + 32'he9b5dba5 + w3;
            end
            wire [255:0] ast [0:NS];
            wire [31:0]  ahk [0:NS];
            assign ast[0] = a_st0; assign ahk[0] = a_hk0;
            for (s = 0; s < NS; s = s + 1) begin : ha
                wire [255:0] nst; wire [511:0] nw_unused; wire [31:0] nhk;
                reg  [255:0] st_q; reg [31:0] hk_q;
                sha256_rounds_m #(.R((61 - s * RPS) < RPS ? (61 - s * RPS) : RPS), .START(3 + s * RPS)) r (
                    .st_in(ast[s]), .w_in(aw[s]), .hkw_in(ahk[s]), .st_out(nst), .w_out(nw_unused), .hkw_out(nhk));
                always @(posedge clk) begin st_q <= nst; hk_q <= nhk; end
                assign ast[s + 1] = st_q; assign ahk[s + 1] = hk_q;
            end

            wire [255:0] f1 = ast[NS];
            wire [255:0] d1 = {my_mid[255:224] + f1[255:224], my_mid[223:192] + f1[223:192],
                               my_mid[191:160] + f1[191:160], my_mid[159:128] + f1[159:128],
                               my_mid[127:96] + f1[127:96], my_mid[95:64] + f1[95:64],
                               my_mid[63:32] + f1[63:32], my_mid[31:0] + f1[31:0]};
            reg [511:0] b_w0;
            reg [31:0]  b_hk0;
            always @(posedge clk) begin
                b_w0  <= {d1, 32'h80000000, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd256};
                b_hk0 <= d1[255:224] + 32'h5be0cd19 + 32'h428a2f98;
            end
            wire [255:0] bst [0:NS];
            wire [511:0] bw  [0:NS];
            wire [31:0]  bhk [0:NS];
            assign bst[0] = 256'h6a09e667bb67ae853c6ef372a54ff53a510e527f9b05688c1f83d9ab5be0cd19;
            assign bw[0] = b_w0; assign bhk[0] = b_hk0;
            for (s = 0; s < NS; s = s + 1) begin : hb
                wire [255:0] nst; wire [511:0] nw; wire [31:0] nhk;
                reg  [255:0] st_q; reg [511:0] w_q; reg [31:0] hk_q;
                sha256_rounds_m #(.R((61 - s * RPS) < RPS ? (61 - s * RPS) : RPS), .START(s * RPS)) r (
                    .st_in(bst[s]), .w_in(bw[s]), .hkw_in(bhk[s]), .st_out(nst), .w_out(nw), .hkw_out(nhk));
                always @(posedge clk) begin st_q <= nst; w_q <= nw; hk_q <= nhk; end
                assign bst[s + 1] = st_q; assign bw[s + 1] = w_q; assign bhk[s + 1] = hk_q;
            end
            assign lane_h7[l] = bst[NS][127:96] + 32'h5be0cd19;
        end
    endgenerate

    integer k;
    always @(posedge clk) begin
        out_valid <= (fill >= LAT[6:0] - 7'd1);
        nonce_out <= nonce - (LAT[31:0] - 32'd1);
        for (k = 0; k < N; k = k + 1) begin
            h7_out[32 * k +: 32] <= lane_h7[k];
            found[k] <= (fill >= LAT[6:0] - 7'd1) && (lane_h7[k] == 32'd0);
        end
    end
endmodule

`default_nettype wire
