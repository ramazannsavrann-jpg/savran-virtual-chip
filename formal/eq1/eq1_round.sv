// EQ-1: the Miner Core is a pipeline of sha256_rounds_m stages. This proves, for every input, that one stage
// sha256_rounds_m #(R, START) equals an independent FIPS 180-4 reference for R rounds starting at round START:
// state (256 b), message-schedule window (512 b) and the precomputed h+K+W term for the next stage (32 b).
// Interface convention (from the RTL ports, checked here): window slot k (bits [511-32k -: 32]) = W[START+k],
// k = 0..15; hkw_in = h + K[START] + W[START]. Each round produces W[t+16] = s1(W[t+14]) + W[t+9] + s0(W[t+1]) + W[t].
// All inputs are free; no assumptions. bad == 0 must hold for all inputs.
`default_nettype none
module eq1_round #(
    parameter integer R = 1,
    parameter integer START = 0
) (
    input  wire [255:0] st,
    input  wire [511:0] win,
    input  wire [31:0]  hkw,
    output wire         bad      // 1 = RTL and reference differ; must be 0 for all inputs
);
    wire [255:0] st_rtl;
    wire [511:0] w_rtl;
    wire [31:0]  hk_rtl;
    sha256_rounds_m #(.R(R), .START(START)) dut (.st_in(st), .w_in(win), .hkw_in(hkw),
                                                .st_out(st_rtl), .w_out(w_rtl), .hkw_out(hk_rtl));

    // ---- reference, written from FIPS 180-4 section 4.1.2 / 6.2.2 (not copied from the RTL)
    function automatic [31:0] rr(input [31:0] x, input integer n);
        rr = (x >> n) | (x << (32 - n));
    endfunction
    function automatic [31:0] K(input integer t);
        reg [31:0] k [0:63];
        begin
            k[ 0]=32'h428a2f98; k[ 1]=32'h71374491; k[ 2]=32'hb5c0fbcf; k[ 3]=32'he9b5dba5; k[ 4]=32'h3956c25b; k[ 5]=32'h59f111f1;
            k[ 6]=32'h923f82a4; k[ 7]=32'hab1c5ed5; k[ 8]=32'hd807aa98; k[ 9]=32'h12835b01; k[10]=32'h243185be; k[11]=32'h550c7dc3;
            k[12]=32'h72be5d74; k[13]=32'h80deb1fe; k[14]=32'h9bdc06a7; k[15]=32'hc19bf174; k[16]=32'he49b69c1; k[17]=32'hefbe4786;
            k[18]=32'h0fc19dc6; k[19]=32'h240ca1cc; k[20]=32'h2de92c6f; k[21]=32'h4a7484aa; k[22]=32'h5cb0a9dc; k[23]=32'h76f988da;
            k[24]=32'h983e5152; k[25]=32'ha831c66d; k[26]=32'hb00327c8; k[27]=32'hbf597fc7; k[28]=32'hc6e00bf3; k[29]=32'hd5a79147;
            k[30]=32'h06ca6351; k[31]=32'h14292967; k[32]=32'h27b70a85; k[33]=32'h2e1b2138; k[34]=32'h4d2c6dfc; k[35]=32'h53380d13;
            k[36]=32'h650a7354; k[37]=32'h766a0abb; k[38]=32'h81c2c92e; k[39]=32'h92722c85; k[40]=32'ha2bfe8a1; k[41]=32'ha81a664b;
            k[42]=32'hc24b8b70; k[43]=32'hc76c51a3; k[44]=32'hd192e819; k[45]=32'hd6990624; k[46]=32'hf40e3585; k[47]=32'h106aa070;
            k[48]=32'h19a4c116; k[49]=32'h1e376c08; k[50]=32'h2748774c; k[51]=32'h34b0bcb5; k[52]=32'h391c0cb3; k[53]=32'h4ed8aa4a;
            k[54]=32'h5b9cca4f; k[55]=32'h682e6ff3; k[56]=32'h748f82ee; k[57]=32'h78a5636f; k[58]=32'h84c87814; k[59]=32'h8cc70208;
            k[60]=32'h90befffa; k[61]=32'ha4506ceb; k[62]=32'hbef9a3f7; k[63]=32'hc67178f2;
            K = (t > 63) ? 32'hc67178f2 : k[t];  // the RTL uses K63 past round 63 (never consumed); same here
        end
    endfunction
    reg [31:0] a, b, c, d, e, f, g, h, T1, T2, hk, wn;
    reg [31:0] W [0:15];
    reg [255:0] st_ref;
    reg [511:0] w_ref;
    integer i, j;
    always @(*) begin
        {a, b, c, d, e, f, g, h} = st;
        for (j = 0; j < 16; j = j + 1) W[j] = win[511 - 32 * j -: 32];
        hk = hkw;                                              // h + K[t] + W[t] for the first round
        for (i = 0; i < R; i = i + 1) begin
`ifdef MUT_ROT
            T1 = hk + (rr(e, 7) ^ rr(e, 11) ^ rr(e, 25)) + ((e & f) ^ (~e & g));  // mutant: must fail
`else
            T1 = hk + (rr(e, 6) ^ rr(e, 11) ^ rr(e, 25)) + ((e & f) ^ (~e & g));
`endif
            T2 = (rr(a, 2) ^ rr(a, 13) ^ rr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c));
            h = g; g = f; f = e; e = d + T1; d = c; c = b; b = a; a = T1 + T2;
            wn = (rr(W[14], 17) ^ rr(W[14], 19) ^ (W[14] >> 10)) + W[9] + (rr(W[1], 7) ^ rr(W[1], 18) ^ (W[1] >> 3)) + W[0];
            for (j = 0; j < 15; j = j + 1) W[j] = W[j + 1];
            W[15] = wn;
`ifdef MUT_K
            hk = h + K(START + i + 2) + W[0];                   // mutant (wrong round constant): must fail
`else
            hk = h + K(START + i + 1) + W[0];                   // next round: h + K[t+1] + W[t+1]
`endif
        end
        st_ref = {a, b, c, d, e, f, g, h};
        for (j = 0; j < 16; j = j + 1) w_ref[511 - 32 * j -: 32] = W[j];
    end
    wire ok;
    assign bad = !ok;
`ifdef MUT_SIG
    assign ok = (st_rtl == st_ref) && (w_rtl == {w_ref[511:32], w_ref[31:0] ^ 32'h1});  // mutant: must fail
`else
    assign ok = (st_rtl == st_ref) && (w_rtl == w_ref) && (hk_rtl == hk);
`endif
endmodule
