`timescale 1ns/1ps

module tb_rot_r;

  // DUT I/O
  reg  [7:0] data;
  reg  [2:0] amt;
  wire [7:0] out;

  // ---- DUT (pure Verilog version) ----
  rot_r_dup_slice #(.W(8)) dut (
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
    input [7:0] d;
    input [2:0] k;
    reg   [7:0]  exp;
    reg   [15:0] doubled;  // {d,d}
    reg   [15:0] shifted;  // {d,d} >> k
  begin
    doubled = {d, d};
    shifted = doubled >> k;
    exp     = shifted[7:0];

    data = d;
    amt  = k;
    #1;

    if (out !== exp) begin
      $display("FAIL: data=%08b amt=%0d  {d,d}=%016b >>%0d = %016b  out=%08b exp=%08b",
               d, k, doubled, k, shifted, out, exp);
    end else begin
      $display("PASS: data=%08b amt=%0d  {d,d}=%016b >>%0d = %016b  out=%08b",
               d, k, doubled, k, shifted, out);
    end
  end
  endtask

  integer d, k;
  initial begin
    // Exhaustive for 8-bit
    for (d = 0; d < 256; d = d + 1) begin
      for (k = 0; k < 8;   k = k + 1) begin
        check(d[7:0], k[2:0]);
      end
    end
    $display("Done.");
    $finish;
  end

endmodule
