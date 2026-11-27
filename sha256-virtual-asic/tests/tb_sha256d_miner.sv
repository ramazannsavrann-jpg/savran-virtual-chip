// Runs the miner for CYCLES clocks on one job and logs every valid output (nonce, H7, found).
`timescale 1ns/1ps
module tb_sha256d_miner;
    parameter int CYCLES = 400;
    logic clk = 0, rst_n = 0, run = 0;
    logic [31:0] nonce_start, w2, w16, w17;
    logic [255:0] mid, st3;
    logic found, out_valid;
    logic [31:0] found_nonce, h7_out, nonce_out;
    logic [607:0] job [1];
    int fd;
    parameter int RPS = 1;
    sha256d_miner #(.RPS(RPS)) dut (.*);
    always #5 clk = ~clk;
    initial begin
        $readmemh("job.hex", job);
        {mid, st3, w2, w16, w17} = job[0];
        nonce_start = 0;
        fd = $fopen("results.txt", "w");
        $value$plusargs("START=%d", nonce_start);
        repeat (2) @(negedge clk);
        rst_n = 1; run = 1;
        repeat (CYCLES) begin
            @(negedge clk);
            if (out_valid) $fwrite(fd, "%0d %08h %0d\n", nonce_out, h7_out, found);
        end
        $fclose(fd);
        $finish;
    end
endmodule
