// Vector-driven testbench: reads state/block pairs, writes digests and cycle counts.
`timescale 1ns/1ps
module tb_sha256_core;
    parameter int UNROLL = 1;
    parameter int N = 1;

    logic clk = 0, rst_n = 0, start = 0;
    logic [255:0] state_in, digest;
    logic [511:0] block_in;
    logic busy, done;
    logic [767:0] vec [N];
    int fd, cycles;

    sha256_core #(.UNROLL(UNROLL)) dut (.*);

    always #5 clk = ~clk;

    initial begin
        $readmemh("vectors.hex", vec);
        fd = $fopen("results.txt", "w");
        repeat (2) @(posedge clk);
        rst_n = 1;
        for (int i = 0; i < N; i++) begin
            @(negedge clk);
            state_in = vec[i][767:512];
            block_in = vec[i][511:0];
            start = 1;
            @(negedge clk);
            start = 0;
            cycles = 1;
            while (!done) begin @(negedge clk); cycles++; end
            $fwrite(fd, "%064h %0d\n", digest, cycles);
        end
        $fclose(fd);
        $finish;
    end
endmodule
