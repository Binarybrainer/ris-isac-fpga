// Block 4: ISAC sensing correlator (matched filter, real-valued).
// Known transmit code s[0..L-1] in {+1,-1} (bit of CODE: 1 -> +1, 0 -> -1).
// Received samples x[m] pass through a window of L registers.
// Output: y[n] = sum_{k=0}^{L-1} s[L-1-k] * x[n-k]
// If the echo is x[m] = g*s[m-D], the peak occurs at n = D + (L-1)
// with value g*L, so the delay estimate is D = peak_n - (L-1).
`timescale 1ns/1ps
module isac_corr #(
    parameter W    = 8,
    parameter L    = 4,
    parameter [3:0] CODE = 4'b1011   // s[0]=+1, s[1]=+1, s[2]=-1, s[3]=+1
)(
    input  wire                  clk,
    input  wire                  rst,
    input  wire signed [W-1:0]   in,
    output wire signed [15:0]    out
);
    reg signed [W-1:0] win [0:L-1];
    reg signed [15:0]  acc;
    integer k;

    always @(posedge clk) begin
        if (rst) begin
            for (k = 0; k < L; k = k + 1) win[k] <= 0;
        end else begin
            win[0] <= in;
            for (k = 1; k < L; k = k + 1) win[k] <= win[k-1];
        end
    end

    always @(*) begin
        acc = 0;
        for (k = 0; k < L; k = k + 1) begin
            if (CODE[L-1-k]) acc = acc + win[k];
            else             acc = acc - win[k];
        end
    end

    assign out = acc;
endmodule
