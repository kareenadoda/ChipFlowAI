`timescale 1ns/1ps
module tb;
  integer errors = 0;

  task check(input [255:0] name, input [31:0] got, input [31:0] expected);
    if (got !== expected) begin
      errors = errors + 1;
      if (errors <= 8)
        $display("FAIL t=%0t %0s: expected %0d (0x%0h), got %0d (0x%0h)",
                 $time, name, expected, expected, got, got);
    end
  endtask
  task finish_test;
    begin
      if (errors == 0) $display("RESULT: PASS");
      else $display("RESULT: FAIL (%0d mismatches)", errors);
      $finish;
    end
  endtask
  initial begin
    $timeformat(-9, 0, " ns", 0);
    $dumpfile("wave.vcd");
    $dumpvars(0, tb);
    #200000 $display("RESULT: FAIL (timeout)");
    $finish;
  end

  reg [7:0] d; reg [2:0] amt; wire [7:0] q; integer i, j; reg [7:0] e;
  rotate_left dut(.d(d), .amt(amt), .q(q));
  initial begin
    for (i = 0; i < 80; i = i + 1) begin
      d = (i < 8) ? 8'h81 : $random; amt = i % 8;
      for (j = 0; j < 8; j = j + 1) e[(j + amt) % 8] = d[j];
      #10 check("q", q, e);
    end
    finish_test;
  end
endmodule
