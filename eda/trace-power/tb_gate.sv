// ARGE-M2: gate-level nonce scan of a synthesized Miner Core netlist, for traced power.
// Dumps a VCD window of WIN cycles after FILL cycles (pipeline full), logs every valid output.
`timescale 1ns/1ps
module tb_gate;
    parameter int FILL = 400;
    parameter int WIN = 600;
    logic clk = 0, rst_n = 0, run = 0;
    logic [31:0] nonce_start, w2, w16, w17;
    logic [255:0] mid, st3;
    logic found, out_valid;
    logic [31:0] found_nonce, h7_out, nonce_out;
    logic [607:0] job [1];
    int fd;
    miner_w dut (.*);
    always #2.5 clk = ~clk;   // 5 ns clock (power is reported at the 5 ns SDC clock)
    initial begin
        $readmemh("job.hex", job);
        {mid, st3, w2, w16, w17} = job[0];
        nonce_start = 0;
        if (!$value$plusargs("START=%d", nonce_start)) nonce_start = 0;
        fd = $fopen("results.txt", "w");
        repeat (2) @(negedge clk);
        rst_n = 1; run = 1;
        repeat (FILL) begin
            @(negedge clk);
            if (out_valid) $fwrite(fd, "%0d %08h %0d\n", nonce_out, h7_out, found);
        end
        @(posedge clk);
        $dumpfile("trace.vcd");
        $dumpvars(0, dut);
        repeat (WIN) begin
            @(negedge clk);
            if (out_valid) $fwrite(fd, "%0d %08h %0d\n", nonce_out, h7_out, found);
        end
        @(posedge clk);
        $fclose(fd);
        $finish;
    end
endmodule
