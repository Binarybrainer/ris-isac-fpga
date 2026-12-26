// Testbench for delay_line (DEPTH=4):
// input stream = (n+1) + j*(-(n+1)) for n = 0..9, then zeros.
// Expected output at cycle n = input at cycle n-DEPTH (zero before that).
`timescale 1ns/1ps
module tb_delay_line;
    localparam W = 8, D = 4;
    reg clk = 0, rst = 1;
    reg  signed [W-1:0] in_re = 0, in_im = 0;
    wire signed [W-1:0] out_re, out_im;
    integer n, errors;
    reg signed [W-1:0] exp_re, exp_im;

    delay_line #(.W(W), .DEPTH(D)) dut (
        .clk(clk), .rst(rst), .in_re(in_re), .in_im(in_im),
        .out_re(out_re), .out_im(out_im));

    always #5 clk = ~clk;

    initial begin
        errors = 0;
        @(posedge clk); #1 rst = 0;
        for (n = 0; n < 14; n = n + 1) begin
            if (n < 10) begin in_re = n + 1; in_im = -(n + 1); end
            else        begin in_re = 0;     in_im = 0;         end
            @(posedge clk); #1;
            if (n + 1 - D < 0) begin exp_re = 0; exp_im = 0; end
            else if (n + 1 - D < 10) begin exp_re = (n + 1 - D) + 1; exp_im = -((n + 1 - D) + 1); end
            else begin exp_re = 0; exp_im = 0; end
            if (out_re !== exp_re || out_im !== exp_im) begin
                errors = errors + 1;
                $display("FAIL cycle=%0d out=(%0d,%0d) exp=(%0d,%0d)", n, out_re, out_im, exp_re, exp_im);
            end else
                $display("PASS cycle=%0d out=(%0d,%0d)", n, out_re, out_im);
        end
        if (errors == 0) $display("TB_RESULT: PASS (all checks)");
        else             $display("TB_RESULT: FAIL errors=%0d", errors);
        $finish;
    end
endmodule
