// SAVRAN SHA-256 compression core (reference implementation generated from SVIR).
// One 64-round compression of one 512-bit block, starting from a given 256-bit state.
// UNROLL = rounds computed per clock cycle (must divide 64): 1, 2, 4, 8, 16, 32, 64.
// Word order: state_in[255:224] = a (H0), block_in[511:480] = W0. digest = state_in + final a..h.
`default_nettype none

module sha256_core #(
    parameter int UNROLL = 1
) (
    input  wire logic         clk,
    input  wire logic         rst_n,
    input  wire logic         start,
    input  wire logic [255:0] state_in,
    input  wire logic [511:0] block_in,
    output logic              busy,
    output logic              done,
    output logic [255:0]      digest
);
    initial begin
        if (64 % UNROLL != 0) $fatal(1, "UNROLL must divide 64");
    end

    localparam logic [31:0] K [64] = '{
        32'h428a2f98, 32'h71374491, 32'hb5c0fbcf, 32'he9b5dba5, 32'h3956c25b, 32'h59f111f1, 32'h923f82a4, 32'hab1c5ed5,
        32'hd807aa98, 32'h12835b01, 32'h243185be, 32'h550c7dc3, 32'h72be5d74, 32'h80deb1fe, 32'h9bdc06a7, 32'hc19bf174,
        32'he49b69c1, 32'hefbe4786, 32'h0fc19dc6, 32'h240ca1cc, 32'h2de92c6f, 32'h4a7484aa, 32'h5cb0a9dc, 32'h76f988da,
        32'h983e5152, 32'ha831c66d, 32'hb00327c8, 32'hbf597fc7, 32'hc6e00bf3, 32'hd5a79147, 32'h06ca6351, 32'h14292967,
        32'h27b70a85, 32'h2e1b2138, 32'h4d2c6dfc, 32'h53380d13, 32'h650a7354, 32'h766a0abb, 32'h81c2c92e, 32'h92722c85,
        32'ha2bfe8a1, 32'ha81a664b, 32'hc24b8b70, 32'hc76c51a3, 32'hd192e819, 32'hd6990624, 32'hf40e3585, 32'h106aa070,
        32'h19a4c116, 32'h1e376c08, 32'h2748774c, 32'h34b0bcb5, 32'h391c0cb3, 32'h4ed8aa4a, 32'h5b9cca4f, 32'h682e6ff3,
        32'h748f82ee, 32'h78a5636f, 32'h84c87814, 32'h8cc70208, 32'h90befffa, 32'ha4506ceb, 32'hbef9a3f7, 32'hc67178f2
    };

    function automatic logic [31:0] rotr(input logic [31:0] x, input int n);
        return (x >> n) | (x << (32 - n));
    endfunction

    logic [31:0] a, b, c, d, e, f, g, h;
    logic [31:0] w [16];
    logic [31:0] init [8];
    logic [6:0]  t;

    // Combinational: UNROLL rounds from the current registers.
    logic [31:0] na, nb, nc, nd, ne, nf, ng, nh;
    logic [31:0] nw [16];

    always_comb begin
        logic [31:0] t1, t2, s0w, s1w, wnew;
        na = a; nb = b; nc = c; nd = d; ne = e; nf = f; ng = g; nh = h;
        for (int j = 0; j < 16; j++) nw[j] = w[j];
        for (int i = 0; i < UNROLL; i++) begin
            t1 = nh + (rotr(ne, 6) ^ rotr(ne, 11) ^ rotr(ne, 25)) + ((ne & nf) ^ (~ne & ng))
                 + K[6'(int'(t) + i)] + nw[0];
            t2 = (rotr(na, 2) ^ rotr(na, 13) ^ rotr(na, 22)) + ((na & nb) ^ (na & nc) ^ (nb & nc));
            nh = ng; ng = nf; nf = ne; ne = nd + t1; nd = nc; nc = nb; nb = na; na = t1 + t2;
            // Message schedule window: W[t+16] from W[t], W[t+1], W[t+9], W[t+14].
            s0w  = rotr(nw[1], 7) ^ rotr(nw[1], 18) ^ (nw[1] >> 3);
            s1w  = rotr(nw[14], 17) ^ rotr(nw[14], 19) ^ (nw[14] >> 10);
            wnew = nw[0] + s0w + nw[9] + s1w;
            for (int j = 0; j < 15; j++) nw[j] = nw[j + 1];
            nw[15] = wnew;
        end
    end

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            busy <= 1'b0;
            done <= 1'b0;
            t    <= '0;
        end else begin
            done <= 1'b0;
            if (start && !busy) begin
                {a, b, c, d, e, f, g, h} <= state_in;
                for (int j = 0; j < 8; j++)  init[j] <= state_in[255 - 32*j -: 32];
                for (int j = 0; j < 16; j++) w[j]    <= block_in[511 - 32*j -: 32];
                t    <= '0;
                busy <= 1'b1;
            end else if (busy) begin
                a <= na; b <= nb; c <= nc; d <= nd; e <= ne; f <= nf; g <= ng; h <= nh;
                for (int j = 0; j < 16; j++) w[j] <= nw[j];
                t <= t + 7'(UNROLL);
                if (int'(t) + UNROLL == 64) begin
                    busy   <= 1'b0;
                    done   <= 1'b1;
                    digest <= {init[0] + na, init[1] + nb, init[2] + nc, init[3] + nd,
                               init[4] + ne, init[5] + nf, init[6] + ng, init[7] + nh};
                end
            end
        end
    end
endmodule

`default_nettype wire
