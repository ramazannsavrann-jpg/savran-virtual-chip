// PNR test slices: N one-round pipeline stages, narrow I/O (serial input shift register, XOR-folded output)
// so place-and-route measures the per-round register-to-register path of each round style.
`default_nettype none
module slice_base #(parameter integer N = 4) (input wire clk, input wire [31:0] din, output reg [31:0] dout);
    reg [767:0] src;
    always @(posedge clk) src <= {src[735:0], din};
    wire [255:0] st [0:N]; wire [511:0] w [0:N];
    assign st[0] = src[767:512]; assign w[0] = src[511:0];
    genvar s;
    generate for (s = 0; s < N; s = s + 1) begin : g
        wire [255:0] nst; wire [511:0] nw; reg [255:0] sq; reg [511:0] wq;
        sha256_rounds #(.R(1), .START(20 + s)) r (.st_in(st[s]), .w_in(w[s]), .st_out(nst), .w_out(nw));
        always @(posedge clk) begin sq <= nst; wq <= nw; end
        assign st[s + 1] = sq; assign w[s + 1] = wq;
    end endgenerate
    integer i; reg [31:0] x;
    always @(*) begin x = 0; for (i = 0; i < 8; i = i + 1) x = x ^ st[N][32*i +: 32]; for (i = 0; i < 16; i = i + 1) x = x ^ w[N][32*i +: 32]; end
    always @(posedge clk) dout <= x;
endmodule

module slice_pc #(parameter integer N = 4) (input wire clk, input wire [31:0] din, output reg [31:0] dout);
    reg [799:0] src;
    always @(posedge clk) src <= {src[767:0], din};
    wire [255:0] st [0:N]; wire [511:0] w [0:N]; wire [31:0] hk [0:N];
    assign st[0] = src[799:544]; assign w[0] = src[543:32]; assign hk[0] = src[31:0];
    genvar s;
    generate for (s = 0; s < N; s = s + 1) begin : g
        wire [255:0] nst; wire [511:0] nw; wire [31:0] nhk; reg [255:0] sq; reg [511:0] wq; reg [31:0] hq;
        sha256_rounds_pc #(.R(1), .START(20 + s)) r (.st_in(st[s]), .w_in(w[s]), .hkw_in(hk[s]), .st_out(nst), .w_out(nw), .hkw_out(nhk));
        always @(posedge clk) begin sq <= nst; wq <= nw; hq <= nhk; end
        assign st[s + 1] = sq; assign w[s + 1] = wq; assign hk[s + 1] = hq;
    end endgenerate
    integer i; reg [31:0] x;
    always @(*) begin x = hk[N]; for (i = 0; i < 8; i = i + 1) x = x ^ st[N][32*i +: 32]; for (i = 0; i < 16; i = i + 1) x = x ^ w[N][32*i +: 32]; end
    always @(posedge clk) dout <= x;
endmodule
`default_nettype wire

// 16-stage version of the pc slice (less shared I/O overhead per stage), used for energy-per-round estimates.
module slice_pc16 (input wire clk, input wire [31:0] din, output wire [31:0] dout);
    slice_pc #(.N(16)) u (.clk(clk), .din(din), .dout(dout));
endmodule
