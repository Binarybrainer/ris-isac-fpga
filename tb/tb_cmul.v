// Self-checking testbench for cmul (pipelined). Expected: output = product of inputs,
// visible DLAT=2 edges after the input sample is applied. Prints PASS/FAIL.
`timescale 1ns/1ps
module tb_cmul;
    localparam DLAT = 3;
    localparam N    = 6;
    reg clk = 0, rst = 1;
    reg signed [7:0] ar, ai, br, bi;
    wire signed [16:0] pr, pim;
    integer i, errors;
    reg signed [7:0] va [0:N-1], vb [0:N-1], vc [0:N-1], vd [0:N-1];
    reg signed [16:0] er [0:N-1], ei [0:N-1];

    cmul #(.W(8)) dut (.clk(clk), .rst(rst), .a_re(ar), .a_im(ai),
                       .b_re(br), .b_im(bi), .p_re(pr), .p_im(pim));
    always #5 clk = ~clk;

    initial begin
        va[0]= -7;  vb[0]=0;    vc[0]=-6;  vd[0]=0;
        va[1]=-128; vb[1]=-128; vc[1]=-128; vd[1]=127;
        va[2]= 127; vb[2]= 127; vc[2]=-128; vd[2]=-128;
        va[3]= 3;   vb[3]= -4;  vc[3]= 5;  vd[3]= 6;
        va[4]= 0;   vb[4]= 0;   vc[4]= 0;  vd[4]= 0;
        va[5]= -1;  vb[5]= 1;   vc[5]= 1;  vd[5]= -1;
        for (i = 0; i < N; i = i + 1) begin
            er[i] = va[i]*vc[i] - vb[i]*vd[i];
            ei[i] = va[i]*vd[i] + vb[i]*vc[i];
        end
        errors = 0;
        ar = 0; ai = 0; br = 0; bi = 0;
        @(posedge clk); @(posedge clk); #1 rst = 0;
        for (i = 0; i < N + DLAT; i = i + 1) begin
            if (i < N) begin ar = va[i]; ai = vb[i]; br = vc[i]; bi = vd[i]; end
            else       begin ar = 0; ai = 0; br = 0; bi = 0; end
            @(posedge clk); #1;
            if (i >= DLAT) begin
                if (pr !== er[i-DLAT] || pim !== ei[i-DLAT]) begin
                    errors = errors + 1;
                    $display("FAIL idx=%0d got=(%0d,%0d) exp=(%0d,%0d)", i-DLAT, pr, pim, er[i-DLAT], ei[i-DLAT]);
                end
            end
        end
        if (errors == 0) $display("TB_RESULT: PASS (all checks)");
        else             $display("TB_RESULT: FAIL errors=%0d", errors);
        $finish;
    end
endmodule
