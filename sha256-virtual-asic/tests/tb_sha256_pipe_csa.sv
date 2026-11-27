// Streams one vector per clock into sha256_pipe and logs each digest with its output cycle.
`timescale 1ns/1ps
module tb_sha256_pipe_csa;
    parameter int STAGES = 8;
    parameter int N = 1;

    logic clk = 0, rst_n = 0, valid_in = 0;
    logic [255:0] state_in, digest;
    logic [511:0] block_in;
    logic valid_out;
    logic [767:0] vec [N];
    int fd, cycle = 0, outs = 0, first_in_cycle = -1, first_out_cycle = -1;

    sha256_pipe_csa #(.STAGES(STAGES)) dut (.*);

    always #5 clk = ~clk;
    always @(posedge clk) cycle <= cycle + 1;

    always @(negedge clk) if (rst_n && valid_out) begin
        if (first_out_cycle < 0) first_out_cycle = cycle;
        $fwrite(fd, "%064h %0d\n", digest, cycle);
        outs++;
    end

    initial begin
        $readmemh("vectors.hex", vec);
        fd = $fopen("results.txt", "w");
        repeat (2) @(negedge clk);
        rst_n = 1;
        for (int i = 0; i < N; i++) begin
            state_in = vec[i][767:512];
            block_in = vec[i][511:0];
            valid_in = 1;
            if (first_in_cycle < 0) first_in_cycle = cycle;
            @(negedge clk);
        end
        valid_in = 0;
        repeat (STAGES + 4) @(negedge clk);
        $fwrite(fd, "LATENCY %0d\n", first_out_cycle - first_in_cycle);
        $fclose(fd);
        $finish;
    end
endmodule
