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

  reg [3:0] duty = 0; wire out; integer d, i, high;
  pwm dut(.clk(clk), .rst(rst), .duty(duty), .out(out));
  initial begin
    for (d = 0; d < 16; d = d + 1) begin
      rst = 1; duty = d; repeat (2) @(negedge clk);
      rst = 0; high = 0;
      for (i = 0; i < 16; i = i + 1) begin #1 high = high + out; @(negedge clk); end
      check("high_cycles", high, d);
    end
    finish_test;
  end
endmodule
