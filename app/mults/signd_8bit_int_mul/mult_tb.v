module mult_tb;
    reg  [7:0] operand_a, operand_b;
    wire [16:0] result_final;

    baugh_wooley_mul8 uut (
        .operand_a(operand_a),
        .operand_b(operand_b),
        .result_final(result_final)
    );

    reg [1023:0] vcdfile;
    
    reg [7:0] expected_result;
    integer i, j;
    integer pass_count = 0;
    integer fail_count = 0;
    initial begin
        if (!$value$plusargs("vcd=%s", vcdfile)) begin
            vcdfile = "wave_default.vcd";  // fallback
        end

        $dumpfile(vcdfile);
        $dumpvars(0, mult_tb);
        $display("Writing VCD to %s", vcdfile);

        for (i = 0; i < 8; i = i + 1) begin
            for (j = 0; j < 8; j = j + 1) begin
                operand_a = i;
                operand_b = j;
                #1;
                expected_result = i * j;
                    // $display("a = %2d, b = %2d -> result = %3d", i, j, result_final & 8'b01111111);

                // $display("a = %2d, b = %2d -> result = %4d", i, j, result_final);
                // Mask result_final if needed (as in your current display)
                if ((result_final & 8'b01111111)   === expected_result) begin

                    $display("PASS: a = %2d, b = %2d -> result = %3d", i, j, expected_result);
                end else begin
                    $display("❌ FAIL: a = %2d, b = %2d -> result = %3d (expected %3d)",
                        i, j, result_final, expected_result);
                end
                
            end
        end
        $finish;
    end
endmodule
