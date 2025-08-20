`timescale 1ns/1ps

module tb_rot_r;
  parameter WIDTH = 4;

  // DUT I/O
  reg  [WIDTH-1:0] data;
  reg  [2:0] amt;
  wire [WIDTH-1:0] out;

  // ---- DUT (pure Verilog version) ----
  rotate_right_barrel_shifter #(.W(WIDTH)) dut (
    .data(data),
    .amt (amt),
    .out (out)
  );

  // Dump waves for GTKWave
  initial begin
    $dumpfile("tb_rot_r.vcd");
    $dumpvars(0, tb_rot_r);
  end

  // Task to check one (data, amt) pair
  task check;
    input [WIDTH-1:0] d;
    input [2:0] k;
    reg   [WIDTH-1:0]  exp;
    reg   [15:0] doubled;  // {d,d}
    reg   [15:0] shifted;  // {d,d} >> k
  begin
    // doubled = {d, d};
    shifted = d >> k;
    exp     = shifted[WIDTH-1:0];

    data = d;
    amt  = k;
    #1;

    if (out !== exp) begin
      $display("FAIL: data=%04b amt=%0d out=%04b",
               d, k, out);
    end else begin
      $display("PASS: data=%04b amt=%0d out=%04b",
               d, k, out);
    end
  end
  endtask

  integer d, k;
  initial begin
    // Exhaustive for 8-bit
    for (d = 0; d < 256; d = d + 1) begin
      for (k = 0; k < 4;   k = k + 1) begin
        check(d[7:0], k[2:0]);
      end
    end
    $display("Done.");
    $finish;
  end

endmodule
