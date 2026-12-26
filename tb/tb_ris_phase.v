// Testbench for ris_phase: check all 4 codes and that |phasor|^2 == 1.
`timescale 1ns/1ps
module tb_ris_phase;
    reg  [1:0]        code;
    wire signed [1:0] ph_re, ph_im;
    integer errors;
    integer i;
    reg signed [1:0] er, ei;

    ris_phase dut (.code(code), .ph_re(ph_re), .ph_im(ph_im));

    initial begin
        errors = 0;
        for (i = 0; i < 4; i = i + 1) begin
            code = i;
            case (i)
                0: begin er =  1; ei =  0; end
                1: begin er =  0; ei =  1; end
                2: begin er = -1; ei =  0; end
                3: begin er =  0; ei = -1; end
            endcase
            #5;
            if (ph_re !== er || ph_im !== ei) begin
                errors = errors + 1;
                $display("FAIL code=%0d got=(%0d,%0d) exp=(%0d,%0d)", i, ph_re, ph_im, er, ei);
            end else
                $display("PASS code=%0d -> (%0d,%0d)", i, ph_re, ph_im);
            if ((ph_re*ph_re + ph_im*ph_im) !== 1) begin
                errors = errors + 1;
                $display("FAIL magnitude code=%0d", i);
            end
        end
        if (errors == 0) $display("TB_RESULT: PASS (all checks)");
        else             $display("TB_RESULT: FAIL errors=%0d", errors);
        $finish;
    end
endmodule
