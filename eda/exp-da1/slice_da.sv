// EXP-DA1 slice: NST registered stages of sha256_rounds_da (rounds START.., R per stage), inputs registered.
`default_nettype none
module slice_da #(parameter integer R = 1, parameter integer START = 20, parameter integer DA = 0,
                  parameter integer NST = 4) (
    input  wire clk,
    input  wire [255:0] st_i, input wire [511:0] w_i, input wire [31:0] hk_i,
    output wire [255:0] st_o, output wire [511:0] w_o, output wire [31:0] hk_o
);
    wire [255:0] st [0:NST]; wire [511:0] w [0:NST]; wire [31:0] hk [0:NST];
    reg [255:0] s0; reg [511:0] w0; reg [31:0] h0;
    always @(posedge clk) begin s0 <= st_i; w0 <= w_i; h0 <= hk_i; end
    assign st[0] = s0; assign w[0] = w0; assign hk[0] = h0;
    genvar s;
    generate for (s = 0; s < NST; s = s + 1) begin : g
        wire [255:0] ns; wire [511:0] nw; wire [31:0] nh;
        reg [255:0] sq; reg [511:0] wq; reg [31:0] hq;
        sha256_rounds_da #(.R(R), .START(START + s * R), .DA(DA)) r (.st_in(st[s]), .w_in(w[s]), .hkw_in(hk[s]),
            .st_out(ns), .w_out(nw), .hkw_out(nh));
        always @(posedge clk) begin sq <= ns; wq <= nw; hq <= nh; end
        assign st[s+1] = sq; assign w[s+1] = wq; assign hk[s+1] = hq;
    end endgenerate
    assign st_o = st[NST]; assign w_o = w[NST]; assign hk_o = hk[NST];
endmodule
`default_nettype wire
