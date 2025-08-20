module rotate_right_barrel_shifter #(
  parameter int W  = 4,
  localparam int AW = $clog2(W)    // shift-amount width, supports 0..W-1
)(
  input  wire [W-1:0]   data,
  input  wire [AW-1:0]  amt,
  output wire [W-1:0]   out
);
  wire [W-1:0] s[0:AW];   // pipeline of intermediate buses
  assign s[0] = data;

  genvar i;
  generate
    for (i = 0; i < AW; i = i + 1) begin : stage
      localparam integer SHIFT = (1 << i);
      assign s[i+1] = amt[i] ? {{SHIFT{1'b0}}, s[i][W-1:SHIFT]} : s[i];
      // For arithmetic shift, replace {{SHIFT{1'b0}}} with {{SHIFT{s[i][W-1]}}}
    end
  endgenerate

  assign out = s[AW];
endmodule