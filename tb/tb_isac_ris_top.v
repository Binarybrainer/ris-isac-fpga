// Testbench for isac_ris_top (ris codes 0, 180, 90 deg).
// Transmit: t[m] = 2*s[m] for m=0..3 (s={+1,+1,-1,+1}), zero otherwise, real only.
// Model: d[m] = t_re[m]*ph_re ; y[m] = sum_k s[3-k] * d[m-3-k] (matched filter, DEPTH=3 delay).
// Chain latency: cmul has CMLAT=3 register stages (see tb_chain_golden); output at n = y[n-CMLAT].
// Expected: 0 deg -> peak +8 at m=6, 180 deg -> peak -8, 90 deg -> all 0. Prints PASS/FAIL.
`timescale 1ns/1ps
module tb_isac_ris_top;
    localparam CMLAT = 4;
    reg clk = 0, rst = 1;
    reg [1:0] ris_code = 0;
    reg signed [7:0] tx_re = 0, tx_im = 0;
    wire signed [15:0] corr_out;

    integer s [0:3];
    integer t_re [0:13];
    integer ph_re, ph_im, c, n, k, i, m, idx, exp_y, errors, total_err, peak_v, peak_n;
    integer d [0:13];

    isac_ris_top dut (.clk(clk), .rst(rst), .ris_code(ris_code),
                      .tx_re(tx_re), .tx_im(tx_im), .corr_out(corr_out));

    always #5 clk = ~clk;

    task phasor(input integer code, output integer pr, output integer pi);
        begin
            case (code)
                0: begin pr =  1; pi =  0; end
                1: begin pr =  0; pi =  1; end
                2: begin pr = -1; pi =  0; end
                default: begin pr = 0; pi = -1; end
            endcase
        end
    endtask

    task run_case(input integer code);
        begin
            phasor(code, ph_re, ph_im);
            for (i = 0; i < 14; i = i + 1) begin
                t_re[i] = (i < 4) ? 2 * s[i] : 0;
                d[i]    = t_re[i] * ph_re;
            end
            ris_code = code[1:0]; rst = 1; tx_re = 0; tx_im = 0;
            @(posedge clk); #1 rst = 0;
            errors = 0; peak_v = -1000; peak_n = -1;
            for (n = 0; n < 14; n = n + 1) begin
                tx_re = t_re[n]; tx_im = 0;
                @(posedge clk); #1;
                if (n >= CMLAT) begin
                    m = n - CMLAT;
                    exp_y = 0;
                    for (k = 0; k < 4; k = k + 1) begin
                        idx = m - 3 - k;
                        if (idx >= 0) exp_y = exp_y + s[3-k] * d[idx];
                    end
                    if (corr_out !== exp_y) begin
                        errors = errors + 1;
                        $display("  FAIL ris=%0d m=%0d out=%0d exp=%0d", code, m, corr_out, exp_y);
                    end
                    if (corr_out > peak_v) begin peak_v = corr_out; peak_n = m; end
                end
            end
            $display("RIS code=%0d (phasor %0d,%0d): max=%0d at m=%0d, mismatches=%0d",
                     code, ph_re, ph_im, peak_v, peak_n, errors);
            total_err = total_err + errors;
        end
    endtask

    initial begin
        s[0] = 1; s[1] = 1; s[2] = -1; s[3] = 1;
        total_err = 0;
        run_case(0);
        run_case(2);
        run_case(1);
        if (total_err == 0) $display("TB_RESULT: PASS (all checks)");
        else                $display("TB_RESULT: FAIL mismatches=%0d", total_err);
        $finish;
    end
endmodule
