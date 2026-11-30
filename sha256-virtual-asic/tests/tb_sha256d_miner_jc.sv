// EXP-JC1 / EXP-JC1b testbench: sha256d_miner_jc (DUT, variant selected by parameter HKFIX) and sha256d_miner
// (reference) side by side, identical stimulus.
// Written from the port contract and the JOB PROTOCOL only (independent of the jc implementation).
//
// sched.hex holds NSEG segments, one per line, 736 bits each:
//   {mid[255:0], st3[255:0], w2, w16, w17, nonce_start, run_cycles, gap_cycles, flags}   (32-bit fields)
// Segment i: run = 1 for run_cycles clocks with job i on the ports. At the negedge where run drops, the ports
// switch to job i+1 IN THE SAME CYCLE (flags bit2 = 1 delays the switch to one clock before run rises).
// run then stays 0 for gap_cycles >= 1 clocks. flags bit0: put random junk on the job ports during the gap
// (needs gap >= 3); job i+1 is applied one clock before run rises. flags bit1: pulse rst_n = 0 during the
// gap (needs gap >= 3). flags bit2 needs gap >= 2, so nonce_start is always sampled with run = 0.
// Ports never change while run = 1, so the stimulus obeys the JOB PROTOCOL of sha256d_miner.
//
// Outputs:
//   results.txt  "<cycle> <nonce_out> <h7_out> <found> <found_nonce>" for every DUT cycle with out_valid = 1
//   diff.txt     one line per cycle where DUT and reference disagree (empty file = equivalent)
//   summary.txt  "<cycles compared> <reference valid cycles> <dut valid cycles> <mismatch cycles>"
`timescale 1ns/1ps
module tb_sha256d_miner_jc;
    parameter int RPS = 1;
    parameter int MAXSEG = 64;
    parameter int HKFIX = 1;   // DUT variant: 1 = EXP-JC1 (default), 0 = EXP-JC1b; reference is unaffected

    logic clk = 0, rst_n = 0, run = 0;
    logic [31:0] nonce_start, w2, w16, w17;
    logic [255:0] mid, st3;

    logic d_found, d_valid, r_found, r_valid;
    logic [31:0] d_fnonce, d_h7, d_nonce, r_fnonce, r_h7, r_nonce;

    sha256d_miner_jc #(.RPS(RPS), .HKFIX(HKFIX)) dut (
        .clk(clk), .rst_n(rst_n), .run(run), .nonce_start(nonce_start), .mid(mid), .st3(st3),
        .w2(w2), .w16(w16), .w17(w17), .found(d_found), .found_nonce(d_fnonce), .h7_out(d_h7),
        .nonce_out(d_nonce), .out_valid(d_valid));
    sha256d_miner #(.RPS(RPS)) ref_m (
        .clk(clk), .rst_n(rst_n), .run(run), .nonce_start(nonce_start), .mid(mid), .st3(st3),
        .w2(w2), .w16(w16), .w17(w17), .found(r_found), .found_nonce(r_fnonce), .h7_out(r_h7),
        .nonce_out(r_nonce), .out_valid(r_valid));

    always #5 clk = ~clk;

    logic [735:0] sched [MAXSEG];
    int nseg, fd_res, fd_diff, cycle, compared, r_cnt, d_cnt, bad;
    logic armed = 0;

    task automatic apply_job(input int i);
        {mid, st3, w2, w16, w17, nonce_start} = sched[i][735:96];
    endtask

    // Monitor: outputs are registered on posedge, sampled here on negedge.
    always @(negedge clk) begin
        cycle = cycle + 1;
        if (armed) begin
            logic m;
            compared = compared + 1;
            if (r_valid === 1'b1) r_cnt = r_cnt + 1;
            if (d_valid === 1'b1) begin
                d_cnt = d_cnt + 1;
                $fwrite(fd_res, "%0d %0d %08h %0d %0d\n", cycle, d_nonce, d_h7, d_found, d_fnonce);
            end
            m = (d_valid !== r_valid) || (d_found !== r_found);
            if (r_valid === 1'b1)
                m = m || (d_h7 !== r_h7) || (d_nonce !== r_nonce) || (d_fnonce !== r_fnonce);
            if (m) begin
                bad = bad + 1;
                $fwrite(fd_diff, "cycle %0d run %0d ref{v=%0d n=%08h h7=%08h f=%0d fn=%08h} dut{v=%0d n=%08h h7=%08h f=%0d fn=%08h}\n",
                        cycle, run, r_valid, r_nonce, r_h7, r_found, r_fnonce,
                        d_valid, d_nonce, d_h7, d_found, d_fnonce);
            end
        end
    end

    initial begin
        int i, g, runc, gapc, flags;
        cycle = 0; compared = 0; r_cnt = 0; d_cnt = 0; bad = 0;
        nseg = 0;
        if (!$value$plusargs("NSEG=%d", nseg)) nseg = 1;
        $readmemh("sched.hex", sched, 0, nseg - 1);
        fd_res = $fopen("results.txt", "w");
        fd_diff = $fopen("diff.txt", "w");
        apply_job(0);
        repeat (2) @(negedge clk);
        rst_n = 1;
        @(negedge clk);
        armed = 1;
        for (i = 0; i < nseg; i++) begin
            runc = sched[i][95:64]; gapc = sched[i][63:32]; flags = sched[i][31:0];
            run = 1;
            repeat (runc) @(negedge clk);
            run = 0;
            if (i + 1 < nseg && !flags[2]) apply_job(i + 1);   // job change in the same cycle run drops
            for (g = 0; g < gapc; g++) begin
                @(negedge clk);
                if (g < gapc - 2) begin
                    if (flags[0]) {mid, st3, w2, w16, w17, nonce_start} =
                        {$urandom, $urandom, $urandom, $urandom, $urandom, $urandom, $urandom, $urandom,
                         $urandom, $urandom, $urandom, $urandom, $urandom, $urandom, $urandom, $urandom,
                         $urandom, $urandom, $urandom, $urandom};
                    if (flags[1]) rst_n = 0;
                end else if (g == gapc - 2) begin
                    rst_n = 1;                          // final job value is held for >= 1 clock with run = 0
                    if (i + 1 < nseg) apply_job(i + 1);
                end
            end
        end
        repeat (8) @(negedge clk);
        $fclose(fd_res);
        $fclose(fd_diff);
        fd_res = $fopen("summary.txt", "w");
        $fwrite(fd_res, "%0d %0d %0d %0d\n", compared, r_cnt, d_cnt, bad);
        $fclose(fd_res);
        $finish;
    end
endmodule
