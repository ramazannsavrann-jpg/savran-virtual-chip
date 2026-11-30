// EXP-AB1-TP: gate-level nonce scan of the synthesized AsicBoost miner (N lanes), for traced power.
// Same structure and timing as eda/trace-power/tb_gate.sv (ARGE-M2): FILL cycles, then a VCD window of WIN cycles.
// Logs every valid output: nonce, then H7 and found per lane.
`timescale 1ns/1ps
module tb_gate;
    parameter int N = 4;
    parameter int FILL = 200;
    parameter int WIN = 150;
    logic clk = 0, rst_n = 0, run = 0;
    logic [31:0] nonce_start, w2, w16, w17;
    logic [N*256-1:0] mid, st3;
    logic [N-1:0] found;
    logic out_valid;
    logic [N*32-1:0] h7_out;
    logic [31:0] nonce_out;
    logic [255:0] mem [0:2*N];
    int fd, k;
    miner_w dut (.*);
    parameter real HALF = 2.5;  // must match the 5 ns clock in eda/trace-power/trace_power.tcl
    always #(HALF) clk = ~clk;
    task automatic log_row;
        if (out_valid) begin
            $fwrite(fd, "%0d", nonce_out);
            for (k = 0; k < N; k = k + 1) $fwrite(fd, " %08h %0d", h7_out[32*k +: 32], found[k]);
            $fwrite(fd, "\n");
        end
    endtask
    initial begin
        $readmemh("job.hex", mem);
        for (k = 0; k < N; k = k + 1) begin mid[256*k +: 256] = mem[2*k]; st3[256*k +: 256] = mem[2*k+1]; end
        {w2, w16, w17} = mem[2*N][95:0];
        if (!$value$plusargs("START=%d", nonce_start)) nonce_start = 0;
        fd = $fopen("results.txt", "w");
        repeat (2) @(negedge clk);
        rst_n = 1; run = 1;
        repeat (FILL) begin @(negedge clk); log_row(); end
        @(posedge clk);
        $dumpfile("trace.vcd");
        $dumpvars(0, dut);
        repeat (WIN) begin @(negedge clk); log_row(); end
        @(posedge clk);
        $fclose(fd);
        $finish;
    end
endmodule
