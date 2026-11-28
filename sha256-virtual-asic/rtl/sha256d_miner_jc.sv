// SAVRAN Miner Core v1, EXP-JC1 variant: job-constant flip-flops removed from hash 1.
// Same parameter, ports, cycle behaviour and latency as sha256d_miner (sha256d_miner.sv); reuses sha256_rounds_m
// from that file (compile both files together).
//
// Idea: while run = 1 the ports st3/w16/w17 are stable (JOB PROTOCOL in sha256d_miner.sv). In hash 1 some fields
// of the pipeline registers only ever hold copies of those per-job constants. Instead of carrying them stage by
// stage, the next stage reads them combinationally from the ports; the registered copies become unloaded and
// synthesis removes them. No work is skipped (every round is still computed), so ADR-007 is not involved; the
// equivalence argument is: a pipeline value that is a pure function of job constants equals the same function of
// the ports at any cycle in which the ports hold the same job, and only such cycles produce out_valid = 1 outputs.
//
// Let n = number of hash-1 rounds (round 3 is the first) already applied at a register boundary s
// (n = min(61, s * RPS); s = 0 is the input register). State {a,b,c,d,e,f,g,h}, st3 = {A,B,C,D,E,F,G,H}:
//   state:  n=0 all = st3 | n=1 b=A c=B d=C f=E g=F h=G | n=2 c=A d=B g=E h=F | n=3 d=A h=E | a,e never (n>=1)
//           (the h overrides are harmless but save nothing: h is never read by a round, hkw carries it, so the
//           h flip-flops are already dead in sha256d_miner at every boundary except the last one)
//   hkw  :  (= h_{n} + K[3+n] + W[3+n], computed in sha256_rounds_m from g before the shift)
//           n=1: G + K4 + 0x80000000 | n=2: F + K5 + 0 | n=3: E + K6 + 0 | n=0 depends on W3 (nonce): kept
//           Parameter HKFIX=0 (EXP-JC1b) disables this override and keeps the 96 hkw FFs (no port adder in front
//           of the round logic); expected FF savings at RPS=1 are then 1,440 instead of 1,536.
//   W    :  window holds W[3+n]..W[18+n] (W[3+n] at [511:480]); W16 sits at bits [95+32n:64+32n] while n<=13,
//           W17 at [63+32n:32+32n] while n<=14 (W16 at the top word for n=13 is still read by that round's
//           wnew = W[t-16] + ..., so it is overridden too). W19..W21 depend on W3/W18 (nonce). W4..W15 are literals already.
//
// JOB PROTOCOL (unchanged): mid/st3/w2/w16/w17/nonce_start may change only while run = 0.
`default_nettype none

module sha256d_miner_jc #(
    parameter integer RPS   = 1, // rounds per pipeline stage (EXP-0011)
    parameter integer HKFIX = 1  // 1 = EXP-JC1 (hkw override for n=1..3), 0 = EXP-JC1b (registered hkw kept)
) (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         run,
    input  wire [31:0]  nonce_start,
    input  wire [255:0] mid,        // midstate (state after header bytes 0..63), constant per job
    input  wire [255:0] st3,        // state after rounds 0..2 of block 2, constant per job (host precompute)
    input  wire [31:0]  w2,         // block-2 word W2 (header bytes 72..75), constant per job
    input  wire [31:0]  w16,        // W16 of block 2, nonce-independent, constant per job
    input  wire [31:0]  w17,        // W17 of block 2, nonce-independent, constant per job
    output reg          found,
    output reg  [31:0]  found_nonce,
    output reg  [31:0]  h7_out,     // H7 of the nonce that left the pipeline this cycle (debug/verification)
    output reg  [31:0]  nonce_out,
    output reg          out_valid
);
    localparam integer NS  = (61 + RPS - 1) / RPS;  // stages per hash (61 rounds each)
    localparam integer LAT = 2 * NS + 3;            // input reg + NS stages + mid reg + NS stages + output reg

    function automatic [31:0] rotr(input [31:0] x, input integer n);
        rotr = (x >> n) | (x << (32 - n));
    endfunction
    function automatic [31:0] bswap(input [31:0] x);
        bswap = {x[7:0], x[15:8], x[23:16], x[31:24]};
    endfunction

    // ---- job-constant field overrides (n = hash-1 rounds applied at the boundary; n is a constant per instance)
    // State after n rounds: replace the fields that are still copies of st3.
    function automatic [255:0] st_fix(input [255:0] q, input [255:0] c, input integer n);
        st_fix = q;
        case (n)
            0: st_fix = c;
            1: begin st_fix[223:128] = c[255:160]; st_fix[95:0] = c[127:32]; end  // b,c,d = A,B,C ; f,g,h = E,F,G
            2: begin st_fix[191:128] = c[255:192]; st_fix[63:0] = c[127:64]; end  // c,d = A,B ; g,h = E,F
            3: begin st_fix[159:128] = c[255:224]; st_fix[31:0] = c[127:96]; end  // d = A ; h = E
            default: ;
        endcase
    endfunction
    // hkw after n rounds = h_n + K[3+n] + W[3+n]; constant for n = 1..3 (h_n = G,F,E ; W4 = 0x80000000, W5 = W6 = 0).
    function automatic [31:0] hk_fix(input [31:0] q, input [95:0] efg, input integer n);  // efg = {E,F,G}
        case (n)
            1: hk_fix = efg[31:0] + 32'h3956c25b + 32'h80000000;  // G + K4 + W4
            2: hk_fix = efg[63:32] + 32'h59f111f1;                 // F + K5 + W5 (0)
            3: hk_fix = efg[95:64] + 32'h923f82a4;                // E + K6 + W6 (0)
            default: hk_fix = q;
        endcase
    endfunction
    // W window after n rounds: word k (bits [32k+31:32k], k = 0 is the newest word) holds W[18+n-k]; so W16 is
    // word 2+n (exists while n<=13) and W17 is word 1+n (while n<=14). Pure per-word selection with constant
    // conditions (no masks), so after elaboration this is wiring only and literal words keep folding.
    function automatic [511:0] w_fix(input [511:0] q, input [31:0] x16, input [31:0] x17, input integer n);
        integer k;
        for (k = 0; k < 16; k = k + 1) begin
            if (k == n + 2)      w_fix[32 * k +: 32] = x16;
            else if (k == n + 1) w_fix[32 * k +: 32] = x17;
            else                 w_fix[32 * k +: 32] = q[32 * k +: 32];
        end
    endfunction

    reg [31:0] nonce;
    reg [6:0]  fill;  // counts cycles until the pipeline holds valid data
    always @(posedge clk) begin
        if (!rst_n || !run) begin nonce <= nonce_start; fill <= 7'd0; end
        else begin nonce <= nonce + 32'd1; if (fill != 7'd127) fill <= fill + 7'd1; end
    end

    // ---------------- input stage: window for round 3 = W3..W18, hkw3 = h3 + K3 + W3
    // The state register (= st3) is gone: stage 0 reads st3 directly. The w16/w17 fields of a_w0 are written but
    // overridden by w_fix below, so synthesis removes those 64 flip-flops.
    wire [31:0] w3  = bswap(nonce);
    wire [31:0] w18 = (rotr(w16, 17) ^ rotr(w16, 19) ^ (w16 >> 10)) + (rotr(w3, 7) ^ rotr(w3, 18) ^ (w3 >> 3)) + w2;
    reg  [511:0] a_w0;
    reg  [31:0]  a_hk0;
    always @(posedge clk) begin
        a_w0  <= {w3, 32'h80000000, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd640,
                  w16, w17, w18};
        a_hk0 <= st3[31:0] + 32'he9b5dba5 + w3;
    end

    // ---------------- hash 1: rounds 3..63
    wire [255:0] ast [0:NS];
    wire [511:0] aw  [0:NS];
    wire [31:0]  ahk [0:NS];
    assign ast[0] = st3;  // st_fix(.., 0) = st3
    assign aw[0]  = w_fix(a_w0, w16, w17, 0);
    assign ahk[0] = a_hk0;
    genvar s;
    generate
        for (s = 0; s < NS; s = s + 1) begin : ha
            localparam integer NB = ((s + 1) * RPS > 61) ? 61 : (s + 1) * RPS;  // rounds applied after this stage
            wire [255:0] nst; wire [511:0] nw; wire [31:0] nhk;
            reg  [255:0] st_q; reg [511:0] w_q; reg [31:0] hk_q;
            sha256_rounds_m #(.R((61 - s * RPS) < RPS ? (61 - s * RPS) : RPS), .START(3 + s * RPS)) r (.st_in(ast[s]), .w_in(aw[s]), .hkw_in(ahk[s]),
                                                       .st_out(nst), .w_out(nw), .hkw_out(nhk));
            always @(posedge clk) begin st_q <= nst; w_q <= nw; hk_q <= nhk; end
            assign ast[s + 1] = st_fix(st_q, st3, NB);
            assign aw[s + 1]  = w_fix(w_q, w16, w17, NB);
            // HKFIX is a constant: the unused branch is removed at elaboration (HKFIX=0 keeps hk_q, i.e. the hkw FFs).
            assign ahk[s + 1] = (HKFIX != 0) ? hk_fix(hk_q, st3[127:32], NB) : hk_q;
        end
    endgenerate

    // ---------------- middle stage: digest1 = mid + state, block for hash 2, hkw0 = IV_h + K0 + W0
    wire [255:0] f1 = ast[NS];
    wire [255:0] d1 = {mid[255:224] + f1[255:224], mid[223:192] + f1[223:192], mid[191:160] + f1[191:160],
                       mid[159:128] + f1[159:128], mid[127:96] + f1[127:96], mid[95:64] + f1[95:64],
                       mid[63:32] + f1[63:32], mid[31:0] + f1[31:0]};
    reg [511:0] b_w0;
    reg [31:0]  b_hk0;
    always @(posedge clk) begin
        b_w0  <= {d1, 32'h80000000, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd256};
        b_hk0 <= d1[255:224] + 32'h5be0cd19 + 32'h428a2f98;
    end

    // ---------------- hash 2: rounds 0..60 from the constant IV (identical to sha256d_miner)
    wire [255:0] bst [0:NS];
    wire [511:0] bw  [0:NS];
    wire [31:0]  bhk [0:NS];
    assign bst[0] = 256'h6a09e667bb67ae853c6ef372a54ff53a510e527f9b05688c1f83d9ab5be0cd19;
    assign bw[0] = b_w0; assign bhk[0] = b_hk0;
    generate
        for (s = 0; s < NS; s = s + 1) begin : hb
            wire [255:0] nst; wire [511:0] nw; wire [31:0] nhk;
            reg  [255:0] st_q; reg [511:0] w_q; reg [31:0] hk_q;
            sha256_rounds_m #(.R((61 - s * RPS) < RPS ? (61 - s * RPS) : RPS), .START(s * RPS)) r (.st_in(bst[s]), .w_in(bw[s]), .hkw_in(bhk[s]),
                                                   .st_out(nst), .w_out(nw), .hkw_out(nhk));
            always @(posedge clk) begin st_q <= nst; w_q <= nw; hk_q <= nhk; end
            assign bst[s + 1] = st_q; assign bw[s + 1] = w_q; assign bhk[s + 1] = hk_q;
        end
    endgenerate

    // ---------------- output: H7 = e60 + IV7
    wire [31:0] h7 = bst[NS][127:96] + 32'h5be0cd19;
    always @(posedge clk) begin
        out_valid   <= (fill >= LAT[6:0] - 7'd1);
        h7_out      <= h7;
        nonce_out   <= nonce - (LAT[31:0] - 32'd1);
        found       <= (fill >= LAT[6:0] - 7'd1) && (h7 == 32'd0);
        found_nonce <= nonce - (LAT[31:0] - 32'd1);
    end
endmodule

`default_nettype wire
