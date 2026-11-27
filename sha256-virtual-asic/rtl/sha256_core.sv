// SAVRAN SHA-256 compression core (reference implementation generated from SVIR).
// One 64-round compression of one 512-bit block, starting from a given 256-bit state.
// UNROLL = rounds computed per clock cycle (must divide 64): 1, 2, 4, 8, 16, 32, 64.
// Word order: state_in[255:224] = a (H0), block_in[511:480] = W0. digest = state_in + final a..h.
// Written in a conservative SystemVerilog subset so Verilator and Yosys both accept it.
`default_nettype none

module sha256_core #(
    parameter integer UNROLL = 1
) (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         start,
    input  wire [255:0] state_in,
    input  wire [511:0] block_in,
    output reg          busy,
    output reg          done,
    output reg  [255:0] digest
);
    function automatic [31:0] k_const(input [5:0] i);
        case (i)
            6'd0:  k_const = 32'h428a2f98; 6'd1:  k_const = 32'h71374491; 6'd2:  k_const = 32'hb5c0fbcf; 6'd3:  k_const = 32'he9b5dba5;
            6'd4:  k_const = 32'h3956c25b; 6'd5:  k_const = 32'h59f111f1; 6'd6:  k_const = 32'h923f82a4; 6'd7:  k_const = 32'hab1c5ed5;
            6'd8:  k_const = 32'hd807aa98; 6'd9:  k_const = 32'h12835b01; 6'd10: k_const = 32'h243185be; 6'd11: k_const = 32'h550c7dc3;
            6'd12: k_const = 32'h72be5d74; 6'd13: k_const = 32'h80deb1fe; 6'd14: k_const = 32'h9bdc06a7; 6'd15: k_const = 32'hc19bf174;
            6'd16: k_const = 32'he49b69c1; 6'd17: k_const = 32'hefbe4786; 6'd18: k_const = 32'h0fc19dc6; 6'd19: k_const = 32'h240ca1cc;
            6'd20: k_const = 32'h2de92c6f; 6'd21: k_const = 32'h4a7484aa; 6'd22: k_const = 32'h5cb0a9dc; 6'd23: k_const = 32'h76f988da;
            6'd24: k_const = 32'h983e5152; 6'd25: k_const = 32'ha831c66d; 6'd26: k_const = 32'hb00327c8; 6'd27: k_const = 32'hbf597fc7;
            6'd28: k_const = 32'hc6e00bf3; 6'd29: k_const = 32'hd5a79147; 6'd30: k_const = 32'h06ca6351; 6'd31: k_const = 32'h14292967;
            6'd32: k_const = 32'h27b70a85; 6'd33: k_const = 32'h2e1b2138; 6'd34: k_const = 32'h4d2c6dfc; 6'd35: k_const = 32'h53380d13;
            6'd36: k_const = 32'h650a7354; 6'd37: k_const = 32'h766a0abb; 6'd38: k_const = 32'h81c2c92e; 6'd39: k_const = 32'h92722c85;
            6'd40: k_const = 32'ha2bfe8a1; 6'd41: k_const = 32'ha81a664b; 6'd42: k_const = 32'hc24b8b70; 6'd43: k_const = 32'hc76c51a3;
            6'd44: k_const = 32'hd192e819; 6'd45: k_const = 32'hd6990624; 6'd46: k_const = 32'hf40e3585; 6'd47: k_const = 32'h106aa070;
            6'd48: k_const = 32'h19a4c116; 6'd49: k_const = 32'h1e376c08; 6'd50: k_const = 32'h2748774c; 6'd51: k_const = 32'h34b0bcb5;
            6'd52: k_const = 32'h391c0cb3; 6'd53: k_const = 32'h4ed8aa4a; 6'd54: k_const = 32'h5b9cca4f; 6'd55: k_const = 32'h682e6ff3;
            6'd56: k_const = 32'h748f82ee; 6'd57: k_const = 32'h78a5636f; 6'd58: k_const = 32'h84c87814; 6'd59: k_const = 32'h8cc70208;
            6'd60: k_const = 32'h90befffa; 6'd61: k_const = 32'ha4506ceb; 6'd62: k_const = 32'hbef9a3f7; default: k_const = 32'hc67178f2;
        endcase
    endfunction

    function automatic [31:0] rotr(input [31:0] x, input integer n);
        rotr = (x >> n) | (x << (32 - n));
    endfunction

    // Registered state. w holds the 16-word message window, W[t] in w[511:480].
    reg [255:0] st;
    reg [255:0] init;
    reg [511:0] w;
    reg [6:0]   t;

    // Combinational: UNROLL rounds from the current registers.
    reg [255:0] nst;
    reg [511:0] nw;
    reg [31:0]  ra, rb, rc, rd, re, rf, rg, rh, t1, t2, s0w, s1w, wnew;
    integer i;

    always @(*) begin
        {ra, rb, rc, rd, re, rf, rg, rh} = st;
        nw = w;
        for (i = 0; i < UNROLL; i = i + 1) begin
            t1 = rh + (rotr(re, 6) ^ rotr(re, 11) ^ rotr(re, 25)) + ((re & rf) ^ (~re & rg))
                 + k_const(t[5:0] + i[5:0]) + nw[511:480];
            t2 = (rotr(ra, 2) ^ rotr(ra, 13) ^ rotr(ra, 22)) + ((ra & rb) ^ (ra & rc) ^ (rb & rc));
            rh = rg; rg = rf; rf = re; re = rd + t1; rd = rc; rc = rb; rb = ra; ra = t1 + t2;
            // W[t+16] = s1(W[t+14]) + W[t+9] + s0(W[t+1]) + W[t]
            s0w  = rotr(nw[479:448], 7) ^ rotr(nw[479:448], 18) ^ (nw[479:448] >> 3);
            s1w  = rotr(nw[63:32], 17) ^ rotr(nw[63:32], 19) ^ (nw[63:32] >> 10);
            wnew = nw[511:480] + s0w + nw[223:192] + s1w;
            nw   = {nw[479:0], wnew};
        end
        nst = {ra, rb, rc, rd, re, rf, rg, rh};
    end

    always @(posedge clk) begin
        if (!rst_n) begin
            busy <= 1'b0;
            done <= 1'b0;
            t    <= 7'd0;
        end else begin
            done <= 1'b0;
            if (start && !busy) begin
                st   <= state_in;
                init <= state_in;
                w    <= block_in;
                t    <= 7'd0;
                busy <= 1'b1;
            end else if (busy) begin
                st <= nst;
                w  <= nw;
                t  <= t + UNROLL[6:0];
                if ({1'b0, t} + UNROLL[7:0] == 8'd64) begin
                    busy   <= 1'b0;
                    done   <= 1'b1;
                    digest <= {init[255:224] + nst[255:224], init[223:192] + nst[223:192],
                               init[191:160] + nst[191:160], init[159:128] + nst[159:128],
                               init[127:96]  + nst[127:96],  init[95:64]   + nst[95:64],
                               init[63:32]   + nst[63:32],   init[31:0]    + nst[31:0]};
                end
            end
        end
    end
endmodule

`default_nettype wire
