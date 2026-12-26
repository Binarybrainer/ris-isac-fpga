// Block 2: RIS element phase selector (2-bit codebook).
// Each RIS element chooses one of 4 phase states: 0, 90, 180, 270 degrees.
// Output is the unit phasor e^{j*theta} as signed 2-bit (re, im) in {-1,0,1}.
//   code 0 -> 0 deg   -> ( 1,  0)
//   code 1 -> 90 deg  -> ( 0,  1)
//   code 2 -> 180 deg -> (-1,  0)
//   code 3 -> 270 deg -> ( 0, -1)
// Written with continuous assignments (no always @*), so it is valid at time 0 in simulation.
`timescale 1ns/1ps
module ris_phase (
    input  wire [1:0]        code,
    output wire signed [1:0] ph_re,
    output wire signed [1:0] ph_im
);
    assign ph_re = (code == 2'd0) ?  2'sd1 :
                   (code == 2'd2) ? -2'sd1 : 2'sd0;
    assign ph_im = (code == 2'd1) ?  2'sd1 :
                   (code == 2'd3) ? -2'sd1 : 2'sd0;
endmodule
