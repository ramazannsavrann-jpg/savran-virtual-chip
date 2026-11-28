// EXP-DA1: SAVRAN Miner Core with Intel-style round re-timing variants (US10755242, "pre-addition of D").
// Same ports, latency and cycle behaviour as sha256d_miner (rtl/sha256d_miner.sv); only the round arithmetic differs.
//   DA = 0  baseline: identical arithmetic to sha256d_miner (t1 shared by e and a: e = d + t1, a = t1 + t2)
//   DA = 1  pre-added D: the pipeline carries dhkw = d + h + K + W instead of hkw = h + K + W.
//           e_new = dhkw + S1(e) + Ch(e,f,g)            (3 operands instead of 4)
//           a_new = (dhkw - d) + S1 + Ch + S0(a) + Maj  (one flat sum, no shared t1 -> no serial t1 adder)
//           next dhkw = c + g + K + W (c, g become d, h of the next round; known early, off the e/a chain)
//   DA = 3  ablation: no pre-addition, but flat sums (e = d + hkw + S1 + Ch, a = hkw + S1 + Ch + S0 + Maj)
// No flip-flop is added: dhkw replaces hkw bit for bit. No work is skipped (ADR-007 unchanged).
`default_nettype none

module sha256_rounds_da #(
    parameter integer R = 1,
    parameter integer START = 0,
    parameter integer DA = 0
) (
    input  wire [255:0] st_in,
    input  wire [511:0] w_in,
    input  wire [31:0]  hkw_in,   // DA=1: dhkw (d + h + K + W); otherwise hkw (h + K + W)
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

    reg [31:0] ra, rb, rc, rd, re, rf, rg, rh, t1, t2, s0w, s1w, wnew, sg1, ch, sg0, mj, hk, ne, na;
    reg [511:0] nw;
    reg [31:0] hkw;
    integer i;

    always @(*) begin
        {ra, rb, rc, rd, re, rf, rg, rh} = st_in;
        nw = w_in;
        hkw = hkw_in;
        for (i = 0; i < R; i = i + 1) begin
            sg1 = rotr(re, 6) ^ rotr(re, 11) ^ rotr(re, 25);
            ch  = (re & rf) ^ (~re & rg);
            sg0 = rotr(ra, 2) ^ rotr(ra, 13) ^ rotr(ra, 22);
            mj  = (ra & rb) ^ (ra & rc) ^ (rb & rc);
            if (DA == 1) begin
                hk = hkw - rd;                       // h + K + W, from registered/early values only
                ne = hkw + sg1 + ch;                 // e_new = (d + h + K + W) + S1 + Ch
                na = hk + sg1 + ch + sg0 + mj;       // a_new = T1 + T2 as one flat sum
                hkw = rc + rg + k_const(START + i + 1) + nw[479:448];  // next d + h + K + W
            end else if (DA == 3) begin
                ne = rd + hkw + sg1 + ch;
                na = hkw + sg1 + ch + sg0 + mj;
                hkw = rg + k_const(START + i + 1) + nw[479:448];
            end else begin
                t1 = hkw + sg1 + ch;
                t2 = sg0 + mj;
                ne = rd + t1;
                na = t1 + t2;
                hkw = rg + k_const(START + i + 1) + nw[479:448];
            end
            rh = rg; rg = rf; rf = re; re = ne; rd = rc; rc = rb; rb = ra; ra = na;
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

// Miner top: copy of sha256d_miner with sha256_rounds_da and the DA-dependent first hkw/dhkw.
module sha256d_miner_da #(
    parameter integer RPS = 1,
    parameter integer DA = 1
) (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         run,
    input  wire [31:0]  nonce_start,
    input  wire [255:0] mid,
    input  wire [255:0] st3,
    input  wire [31:0]  w2,
    input  wire [31:0]  w16,
    input  wire [31:0]  w17,
    output reg          found,
    output reg  [31:0]  found_nonce,
    output reg  [31:0]  h7_out,
    output reg  [31:0]  nonce_out,
    output reg          out_valid
);
    localparam integer NS  = (61 + RPS - 1) / RPS;
    localparam integer LAT = 2 * NS + 3;

    function automatic [31:0] rotr(input [31:0] x, input integer n);
        rotr = (x >> n) | (x << (32 - n));
    endfunction
    function automatic [31:0] bswap(input [31:0] x);
        bswap = {x[7:0], x[15:8], x[23:16], x[31:24]};
    endfunction

    reg [31:0] nonce;
    reg [6:0]  fill;
    always @(posedge clk) begin
        if (!rst_n || !run) begin nonce <= nonce_start; fill <= 7'd0; end
        else begin nonce <= nonce + 32'd1; if (fill != 7'd127) fill <= fill + 7'd1; end
    end

    wire [31:0] w3  = bswap(nonce);
    wire [31:0] w18 = (rotr(w16, 17) ^ rotr(w16, 19) ^ (w16 >> 10)) + (rotr(w3, 7) ^ rotr(w3, 18) ^ (w3 >> 3)) + w2;
    reg  [255:0] a_st0;
    reg  [511:0] a_w0;
    reg  [31:0]  a_hk0;
    always @(posedge clk) begin
        a_st0 <= st3;
        a_w0  <= {w3, 32'h80000000, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd640,
                  w16, w17, w18};
        if (DA == 1) a_hk0 <= st3[159:128] + st3[31:0] + 32'he9b5dba5 + w3;  // d3 + h3 + K3 + W3
        else         a_hk0 <= st3[31:0] + 32'he9b5dba5 + w3;
    end

    wire [255:0] ast [0:NS];
    wire [511:0] aw  [0:NS];
    wire [31:0]  ahk [0:NS];
    assign ast[0] = a_st0; assign aw[0] = a_w0; assign ahk[0] = a_hk0;
    genvar s;
    generate
        for (s = 0; s < NS; s = s + 1) begin : ha
            wire [255:0] nst; wire [511:0] nw; wire [31:0] nhk;
            reg  [255:0] st_q; reg [511:0] w_q; reg [31:0] hk_q;
            sha256_rounds_da #(.R((61 - s * RPS) < RPS ? (61 - s * RPS) : RPS), .START(3 + s * RPS), .DA(DA)) r (
                .st_in(ast[s]), .w_in(aw[s]), .hkw_in(ahk[s]), .st_out(nst), .w_out(nw), .hkw_out(nhk));
            always @(posedge clk) begin st_q <= nst; w_q <= nw; hk_q <= nhk; end
            assign ast[s + 1] = st_q; assign aw[s + 1] = w_q; assign ahk[s + 1] = hk_q;
        end
    endgenerate

    wire [255:0] f1 = ast[NS];
    wire [255:0] d1 = {mid[255:224] + f1[255:224], mid[223:192] + f1[223:192], mid[191:160] + f1[191:160],
                       mid[159:128] + f1[159:128], mid[127:96] + f1[127:96], mid[95:64] + f1[95:64],
                       mid[63:32] + f1[63:32], mid[31:0] + f1[31:0]};
    reg [511:0] b_w0;
    reg [31:0]  b_hk0;
    always @(posedge clk) begin
        b_w0  <= {d1, 32'h80000000, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd0, 32'd256};
        if (DA == 1) b_hk0 <= d1[255:224] + 32'h5be0cd19 + 32'h428a2f98 + 32'ha54ff53a;  // + IV d
        else         b_hk0 <= d1[255:224] + 32'h5be0cd19 + 32'h428a2f98;
    end

    wire [255:0] bst [0:NS];
    wire [511:0] bw  [0:NS];
    wire [31:0]  bhk [0:NS];
    assign bst[0] = 256'h6a09e667bb67ae853c6ef372a54ff53a510e527f9b05688c1f83d9ab5be0cd19;
    assign bw[0] = b_w0; assign bhk[0] = b_hk0;
    generate
        for (s = 0; s < NS; s = s + 1) begin : hb
            wire [255:0] nst; wire [511:0] nw; wire [31:0] nhk;
            reg  [255:0] st_q; reg [511:0] w_q; reg [31:0] hk_q;
            sha256_rounds_da #(.R((61 - s * RPS) < RPS ? (61 - s * RPS) : RPS), .START(s * RPS), .DA(DA)) r (
                .st_in(bst[s]), .w_in(bw[s]), .hkw_in(bhk[s]), .st_out(nst), .w_out(nw), .hkw_out(nhk));
            always @(posedge clk) begin st_q <= nst; w_q <= nw; hk_q <= nhk; end
            assign bst[s + 1] = st_q; assign bw[s + 1] = w_q; assign bhk[s + 1] = hk_q;
        end
    endgenerate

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
