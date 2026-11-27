// SAVRAN pipelined SHA-256 core: pre-computation + single-expression multi-operand adds (CSA-friendly); of h+K+W (variant of sha256_pipe).
// STAGES pipeline stages, each computing 64/STAGES rounds with constant K (folded at synthesis).
// Accepts one new (state, block) every clock; result appears STAGES cycles later.
// Throughput: 1 compression per cycle. Same word order as sha256_core.
`default_nettype none

module sha256_rounds_csa #(
    parameter integer R = 1,      // rounds in this stage
    parameter integer START = 0   // index of the first round
) (
    input  wire [255:0] st_in,
    input  wire [511:0] w_in,
    input  wire [31:0]  hkw_in,
    output reg  [255:0] st_out,
    output reg  [511:0] w_out,
    output reg  [31:0]  hkw_out
);
    function automatic [31:0] k_const(input integer i);
        case (i)
            0:  k_const = 32'h428a2f98; 1:  k_const = 32'h71374491; 2:  k_const = 32'hb5c0fbcf; 3:  k_const = 32'he9b5dba5;
            4:  k_const = 32'h3956c25b; 5:  k_const = 32'h59f111f1; 6:  k_const = 32'h923f82a4; 7:  k_const = 32'hab1c5ed5;
            8:  k_const = 32'hd807aa98; 9:  k_const = 32'h12835b01; 10: k_const = 32'h243185be; 11: k_const = 32'h550c7dc3;
            12: k_const = 32'h72be5d74; 13: k_const = 32'h80deb1fe; 14: k_const = 32'h9bdc06a7; 15: k_const = 32'hc19bf174;
            16: k_const = 32'he49b69c1; 17: k_const = 32'hefbe4786; 18: k_const = 32'h0fc19dc6; 19: k_const = 32'h240ca1cc;
            20: k_const = 32'h2de92c6f; 21: k_const = 32'h4a7484aa; 22: k_const = 32'h5cb0a9dc; 23: k_const = 32'h76f988da;
            24: k_const = 32'h983e5152; 25: k_const = 32'ha831c66d; 26: k_const = 32'hb00327c8; 27: k_const = 32'hbf597fc7;
            28: k_const = 32'hc6e00bf3; 29: k_const = 32'hd5a79147; 30: k_const = 32'h06ca6351; 31: k_const = 32'h14292967;
            32: k_const = 32'h27b70a85; 33: k_const = 32'h2e1b2138; 34: k_const = 32'h4d2c6dfc; 35: k_const = 32'h53380d13;
            36: k_const = 32'h650a7354; 37: k_const = 32'h766a0abb; 38: k_const = 32'h81c2c92e; 39: k_const = 32'h92722c85;
            40: k_const = 32'ha2bfe8a1; 41: k_const = 32'ha81a664b; 42: k_const = 32'hc24b8b70; 43: k_const = 32'hc76c51a3;
            44: k_const = 32'hd192e819; 45: k_const = 32'hd6990624; 46: k_const = 32'hf40e3585; 47: k_const = 32'h106aa070;
            48: k_const = 32'h19a4c116; 49: k_const = 32'h1e376c08; 50: k_const = 32'h2748774c; 51: k_const = 32'h34b0bcb5;
            52: k_const = 32'h391c0cb3; 53: k_const = 32'h4ed8aa4a; 54: k_const = 32'h5b9cca4f; 55: k_const = 32'h682e6ff3;
            56: k_const = 32'h748f82ee; 57: k_const = 32'h78a5636f; 58: k_const = 32'h84c87814; 59: k_const = 32'h8cc70208;
            60: k_const = 32'h90befffa; 61: k_const = 32'ha4506ceb; 62: k_const = 32'hbef9a3f7; default: k_const = 32'hc67178f2;
        endcase
    endfunction

    function automatic [31:0] rotr(input [31:0] x, input integer n);
        rotr = (x >> n) | (x << (32 - n));
    endfunction

    reg [31:0] ra, rb, rc, rd, re, rf, rg, rh, t1, t2, s0w, s1w, wnew, hk0, sig1, chv, sig0, majv;
    reg [511:0] nw;
    reg [31:0] hkw;
    integer i;

    always @(*) begin
        {ra, rb, rc, rd, re, rf, rg, rh} = st_in;
        nw = w_in;
        hkw = hkw_in;
        for (i = 0; i < R; i = i + 1) begin
            // Multi-operand sums written as single expressions so synthesis can build carry-save trees.
            hk0  = hkw;
            sig1 = rotr(re, 6) ^ rotr(re, 11) ^ rotr(re, 25);
            chv  = (re & rf) ^ (~re & rg);
            sig0 = rotr(ra, 2) ^ rotr(ra, 13) ^ rotr(ra, 22);
            majv = (ra & rb) ^ (ra & rc) ^ (rb & rc);
            hkw  = rg + k_const(START + i + 1) + nw[479:448];  // h(t+1) = g(t), W(t+1)
            rh = rg; rg = rf; rf = re;
            re = rd + hk0 + sig1 + chv;
            rd = rc; rc = rb; rb = ra;
            ra = hk0 + sig1 + chv + sig0 + majv;
            s0w  = rotr(nw[479:448], 7) ^ rotr(nw[479:448], 18) ^ (nw[479:448] >> 3);
            s1w  = rotr(nw[63:32], 17) ^ rotr(nw[63:32], 19) ^ (nw[63:32] >> 10);
            wnew = nw[511:480] + s0w + nw[223:192] + s1w;
            nw   = {nw[479:0], wnew};
        end
        st_out = {ra, rb, rc, rd, re, rf, rg, rh};
        w_out  = nw;
        hkw_out = hkw;
    end
endmodule

module sha256_pipe_csa #(
    parameter integer STAGES = 8
) (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         valid_in,
    input  wire [255:0] state_in,
    input  wire [511:0] block_in,
    output wire         valid_out,
    output wire [255:0] digest
);
    localparam integer R = 64 / STAGES;

    // Stage registers: stage s holds the values after s*R rounds. Index 0 is the input.
    wire [255:0] st   [0:STAGES];
    wire [511:0] w    [0:STAGES];
    wire [255:0] init [0:STAGES];
    wire         v    [0:STAGES];
    wire [31:0]  hk   [0:STAGES];

    // Input register stage: precompute h + K[0] + W[0] (latency STAGES + 1).
    reg [255:0] st_i; reg [511:0] w_i; reg [31:0] hk_i; reg v_i;
    always @(posedge clk) begin
        if (!rst_n) v_i <= 1'b0; else v_i <= valid_in;
        st_i <= state_in; w_i <= block_in; hk_i <= state_in[31:0] + 32'h428a2f98 + block_in[511:480];
    end
    assign st[0] = st_i;
    assign w[0] = w_i;
    assign init[0] = st_i;
    assign v[0] = v_i;
    assign hk[0] = hk_i;

    genvar s;
    generate
        for (s = 0; s < STAGES; s = s + 1) begin : stage
            wire [255:0] nst;
            wire [511:0] nw;
            reg  [255:0] st_q, init_q;
            wire [31:0]  nhk;
            reg  [511:0] w_q;
            reg  [31:0]  hk_q;
            reg          v_q;
            sha256_rounds_csa #(.R(R), .START(s * R)) rounds (
                .st_in(st[s]), .w_in(w[s]), .hkw_in(hk[s]), .st_out(nst), .w_out(nw), .hkw_out(nhk));
            always @(posedge clk) begin
                if (!rst_n) v_q <= 1'b0;
                else        v_q <= v[s];
                st_q   <= nst;
                w_q    <= nw;
                hk_q   <= nhk;
                init_q <= init[s];
            end
            assign st[s + 1] = st_q;
            assign w[s + 1] = w_q;
            assign init[s + 1] = init_q;
            assign v[s + 1] = v_q;
            assign hk[s + 1] = hk_q;
        end
    endgenerate

    wire [255:0] fin = st[STAGES];
    wire [255:0] ini = init[STAGES];
    assign valid_out = v[STAGES];
    assign digest = {ini[255:224] + fin[255:224], ini[223:192] + fin[223:192],
                     ini[191:160] + fin[191:160], ini[159:128] + fin[159:128],
                     ini[127:96]  + fin[127:96],  ini[95:64]   + fin[95:64],
                     ini[63:32]   + fin[63:32],   ini[31:0]    + fin[31:0]};
endmodule

`default_nettype wire
