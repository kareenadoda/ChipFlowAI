`timescale 1ns/1ps
module tb;
  integer errors = 0;
  reg clk = 0, rst = 1;
  always #5 clk = ~clk;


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

  reg sig = 0; wire pulse; reg p; integer i;
  reg [23:0] bits = 24'b0110_0101_1100_0011_1010_0100;
  edge_detector dut(.clk(clk), .rst(rst), .sig(sig), .pulse(pulse));
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; p = 0;
    for (i = 23; i >= 0; i = i - 1) begin
      sig = bits[i]; @(negedge clk);
      check("pulse", pulse, sig && !p); p = sig;
    end
    finish_test;
  end
endmodule
