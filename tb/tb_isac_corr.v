// Testbench for isac_corr (L=4, CODE=1011 -> s = {+1,+1,-1,+1}).
// Echo: x[m] = 2*s[m-3] for m=3..6 (gain 2, delay D=3), zero elsewhere.
// Expected: y[n] = sum_k s[3-k]*x[n-k]; peak at n=6 with value 8;
// estimated delay = peak_n - (L-1) = 3.
`timescale 1ns/1ps
module tb_isac_corr;
    localparam W = 8, L = 4;
    reg clk = 0, rst = 1;
    reg  signed [W-1:0] in = 0;
    wire signed [15:0]  out;
    integer x [0:15];
    integer s [0:3];
    integer n, k, idx, exp_y, errors, peak_n, peak_v;

    isac_corr #(.W(W), .L(L)) dut (.clk(clk), .rst(rst), .in(in), .out(out));

    always #5 clk = ~clk;

    initial begin
        s[0] = 1; s[1] = 1; s[2] = -1; s[3] = 1;
        for (n = 0; n < 16; n = n + 1) x[n] = 0;
        for (n = 3; n <= 6; n = n + 1) x[n] = 2 * s[n-3];

        errors = 0; peak_n = -1; peak_v = -1000;
        @(posedge clk); #1 rst = 0;
        for (n = 0; n < 14; n = n + 1) begin
            in = x[n];
            @(posedge clk); #1;
            exp_y = 0;
            for (k = 0; k < L; k = k + 1) begin
                idx = n - k;
                if (idx >= 0) exp_y = exp_y + s[L-1-k] * x[idx];
            end
            if (out !== exp_y) begin
                errors = errors + 1;
                $display("FAIL n=%0d out=%0d exp=%0d", n, out, exp_y);
            end else
                $display("PASS n=%0d y=%0d", n, out);
            if (out > peak_v) begin peak_v = out; peak_n = n; end
        end
        $display("peak: n=%0d value=%0d -> estimated delay = %0d (true delay = 3)",
                 peak_n, peak_v, peak_n - (L-1));
        if (peak_n == 6 && peak_v == 8 && peak_n - (L-1) == 3 && errors == 0)
            $display("TB_RESULT: PASS (all checks)");
        else
            $display("TB_RESULT: FAIL errors=%0d", errors);
        $finish;
    end
endmodule
