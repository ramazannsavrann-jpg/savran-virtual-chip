// Job protocol test: job A runs, run drops, job B is loaded while run = 0, run rises again.
// Logs "<phase> <nonce> <h7> <found>" for every valid output.
`timescale 1ns/1ps
module tb_sha256d_miner_proto;
    logic clk = 0, rst_n = 0, run = 0;
    logic [31:0] nonce_start, w2, w16, w17;
    logic [255:0] mid, st3;
    logic found, out_valid;
    logic [31:0] found_nonce, h7_out, nonce_out;
    logic [639:0] job [2];   // 608 bits of job data + 32-bit start nonce
    int fd, phase;
    parameter int RPS = 1;
    sha256d_miner #(.RPS(RPS)) dut (.*);
    always #5 clk = ~clk;
    always @(negedge clk) if (out_valid) $fwrite(fd, "%0d %0d %08h %0d\n", phase, nonce_out, h7_out, found);
    initial begin
        $readmemh("jobs.hex", job);
        fd = $fopen("results.txt", "w");
        {mid, st3, w2, w16, w17, nonce_start} = job[0];
        phase = 0;
        repeat (2) @(negedge clk);
        rst_n = 1; run = 1;
        repeat (300) @(negedge clk);
        run = 0; phase = 1;
        @(negedge clk);
        {mid, st3, w2, w16, w17, nonce_start} = job[1];  // change job only while run = 0
        @(negedge clk);
        run = 1;
        repeat (300) @(negedge clk);
        $fclose(fd);
        $finish;
    end
endmodule
