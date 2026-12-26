// Testbench T7.1-T7.3: so isac_ris_top voi golden vectors tung chu ky (bit-exact).
// Vectors: tb/vectors/*.hex, sinh boi tests/gen_vectors.py (60 ca bien + 2000 ngau nhien).
// DLAT = 3: cmul co 3 tang thanh ghi; mo hinh fixed-point (fixedpoint/isac_ris_fx.py) tinh
// dau ra tu cung thoi diem nhu chuoi khong co cmul tre, nen dau ra o chu ky i tuong ung exp[i-DLAT].
`timescale 1ns/1ps
module tb_chain_golden;
    localparam N    = 2060;
    localparam DLAT = 4;
    reg clk = 0;
    reg rst = 1;
    reg [1:0] code;
    reg signed [7:0] tx_re, tx_im;
    wire signed [15:0] corr_out;
    reg [7:0]  txr [0:N-1];
    reg [7:0]  txi [0:N-1];
    reg [1:0]  cd  [0:N-1];
    reg [15:0] exp [0:N-1];
    integer i, errors;

    isac_ris_top dut (.clk(clk), .rst(rst), .ris_code(code),
                      .tx_re(tx_re), .tx_im(tx_im), .corr_out(corr_out));

    always #5 clk = ~clk;

    initial begin
        $readmemh("tb/vectors/tx_re.hex", txr);
        $readmemh("tb/vectors/tx_im.hex", txi);
        $readmemh("tb/vectors/ris_code.hex", cd);
        $readmemh("tb/vectors/corr_exp.hex", exp);
        errors = 0;
        tx_re = 0; tx_im = 0; code = 0;
        @(posedge clk); @(posedge clk);
        #1 rst = 0;
        for (i = 0; i < N; i = i + 1) begin
            tx_re = txr[i]; tx_im = txi[i]; code = cd[i];
            @(posedge clk);
            #1;
            if (i >= DLAT && corr_out !== exp[i-DLAT]) begin
                errors = errors + 1;
                if (errors <= 10)
                    $display("MISMATCH cycle=%0d got=%0d exp=%0d", i, corr_out, $signed(exp[i-DLAT]));
            end
        end
        if (errors == 0) $display("TB_RESULT: PASS cycles=%0d mismatches=0", N);
        else             $display("TB_RESULT: FAIL cycles=%0d mismatches=%0d", N, errors);
        $finish;
    end
endmodule
