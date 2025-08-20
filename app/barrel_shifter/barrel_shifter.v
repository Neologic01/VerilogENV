module rot_r_dup_slice #(
    parameter W = 8
)(
    input  [W-1:0] data,
    input  [2:0]   amt,   // 3 bits are enough for W=8
    output [W-1:0] out
);

  // Concatenate and shift, then slice

  wire [2*W-1:0] doubled;   // temporary double-width vector
  assign doubled = {data, data};
  assign out     = doubled >> amt;   // Verilog auto-truncates to [W-1:0]

endmodule
