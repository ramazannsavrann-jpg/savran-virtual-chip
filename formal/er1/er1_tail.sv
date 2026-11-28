// EXP-ER1: formal proof of the early-reject rule (ADR-007).
// The miners sha256d_miner, sha256d_miner_ab and sha256d_miner_jc run hash 2 for rounds 0..60 only and flag a
// candidate when  e60 + IV7 == 0  (their exact expression: bst[NS][127:96] + 32'h5be0cd19).
// This wrapper:
//  - computes rounds 61..63 with an INDEPENDENT FIPS 180-4 reference (fips_round below, written from the
//    standard), forms the full digest (feed-forward with the IV; hash 2 is one block from the IV) and the full
//    256-bit little-endian Bitcoin compare;
//  - also runs the unchanged RTL round module sha256_rounds_m #(R=3, START=61) and proves it equals the
//    reference (TIE), so the round module and the reference agree for every input.
// All inputs are free (unconstrained): every reachable state and more. No assumptions are used.
`default_nettype none
module er1_tail (
    input wire [255:0] s60,     // {a,b,c,d,e,f,g,h} after round 60 (free)
    input wire [511:0] w60,     // message window entering round 61 (free)
    input wire [31:0]  hkw61,   // h60 + K61 + W61 term (free)
    input wire [255:0] target   // Bitcoin target (free)
);
    // ---- RTL under test: the unchanged round module from rtl/sha256d_miner.sv
    wire [255:0] s63;
    wire [511:0] w_unused;
    wire [31:0]  hk_unused;
`ifdef MUT_DROP4
    // mutant: pretend round 60 may be dropped too (4 rounds after the tested state) -> must fail
    sha256_rounds_m #(.R(4), .START(60)) tail
`else
    sha256_rounds_m #(.R(3), .START(61)) tail
`endif
        (.st_in(s60), .w_in(w60), .hkw_in(hkw61), .st_out(s63), .w_out(w_unused), .hkw_out(hk_unused));

    // ---- independent FIPS 180-4 reference for rounds 61..63 (written from the standard, not from the RTL)
    // Input convention of sha256_rounds_m: hkw61 = h60 + K61 + W61, w60[479:448] = W62, w60[447:416] = W63.
    function automatic [31:0] rr(input [31:0] x, input integer n);
        rr = (x >> n) | (x << (32 - n));
    endfunction
    function automatic [255:0] fips_round(input [255:0] s, input [31:0] hkw);  // hkw = h + K + W
        reg [31:0] a, b, c, d, e, f, g, h, t1, t2;
        begin
            {a, b, c, d, e, f, g, h} = s;
            t1 = hkw + (rr(e, 6) ^ rr(e, 11) ^ rr(e, 25)) + ((e & f) ^ (~e & g));
            t2 = (rr(a, 2) ^ rr(a, 13) ^ rr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c));
            fips_round = {t1 + t2, a, b, c, d + t1, e, f, g};
        end
    endfunction
`ifdef MUT_K
    localparam [31:0] K62 = 32'ha4506ceb;  // mutant: K61 used for round 62 -> TIE must fail
`else
    localparam [31:0] K62 = 32'hbef9a3f7;
`endif
    localparam [31:0] K63 = 32'hc67178f2;
    wire [255:0] r61   = fips_round(s60, hkw61);
    wire [255:0] r62   = fips_round(r61, r61[31:0] + K62 + w60[479:448]);
    wire [255:0] ref63 = fips_round(r62, r62[31:0] + K63 + w60[447:416]);

    localparam [255:0] IV = 256'h6a09e667bb67ae853c6ef372a54ff53a510e527f9b05688c1f83d9ab5be0cd19;

    function automatic [31:0] bswap(input [31:0] x);
        bswap = {x[7:0], x[15:8], x[23:16], x[31:24]};
    endfunction

    // full digest words H0..H7 = reference state after round 63 + IV
    wire [31:0] H [0:7];
    genvar i;
    generate
        for (i = 0; i < 8; i = i + 1) begin : dg
            assign H[i] = ref63[255 - 32 * i -: 32] + IV[255 - 32 * i -: 32];
        end
    endgenerate

    // Bitcoin: hash_int = int.from_bytes(digest[::-1], "big"); digest = H0..H7 big-endian
    wire [255:0] hash_int = {bswap(H[7]), bswap(H[6]), bswap(H[5]), bswap(H[4]),
                             bswap(H[3]), bswap(H[2]), bswap(H[1]), bswap(H[0])};

`ifdef MUT_TARGET
    wire target_ok   = (target[255:225] == 31'd0);              // mutant: target < 2^225 -> must fail
`else
    wire target_ok   = (target[255:224] == 32'd0);              // target < 2^224 (ADR-007 restriction)
`endif
    wire valid_share = target_ok && (hash_int <= target);        // equality is a valid share
`ifdef MUT_WORD
    wire rejected    = (s60[95:64] + 32'h5be0cd19) != 32'd0;     // mutant: f60 instead of e60 -> must fail
`elsif MUT_IV
    wire rejected    = (s60[127:96] + 32'h1f83d9ab) != 32'd0;    // mutant: IV6 instead of IV7 -> must fail
`elsif MUT_NOFF
    wire rejected    = s60[127:96] != 32'd0;                     // mutant: feed-forward forgotten -> must fail
`else
    wire rejected    = (s60[127:96] + 32'h5be0cd19) != 32'd0;    // the miners' early-reject test
`endif

    // property enables (run.sh uses -DONLY_<tag> on mutants so a FAIL names the property; default: all on)
`ifdef ONLY_TIE
    localparam [3:0] EN = 4'b0001;
`elsif ONLY_L1
    localparam [3:0] EN = 4'b0010;
`elsif ONLY_L2
    localparam [3:0] EN = 4'b0100;
`elsif ONLY_MAIN
    localparam [3:0] EN = 4'b1000;
`else
    localparam [3:0] EN = 4'b1111;
`endif

    always @(*) begin
        // TIE: the RTL round module equals the FIPS reference for rounds 61..63, for every input
        if (EN[0]) assert (s63 == ref63);  // @TIE
        // L1: the three dropped rounds only shift e60 into h63 (RTL module), for every input
        if (EN[1]) assert (s63[31:0] == s60[127:96]);  // @L1
        // L2: H7 (64 rounds + feed-forward, reference) == e60 + IV7
        if (EN[2]) assert (H[7] == s60[127:96] + 32'h5be0cd19);  // @L2
        // MAIN (ADR-007): a valid share is never rejected
        if (EN[3] && valid_share) assert (!rejected);  // @MAIN
        // sanity (cover task, satisfiable over free inputs): valid shares exist; the filter is not sufficient
        cover (valid_share);
        cover (target_ok && !rejected && !valid_share);
    end
endmodule
`default_nettype wire
