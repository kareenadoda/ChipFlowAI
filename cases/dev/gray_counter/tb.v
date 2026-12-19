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

  reg en = 1; wire [3:0] gray; reg [3:0] prev, e, b; integer i, j, ones;
  gray_counter dut(.clk(clk), .rst(rst), .en(en), .gray(gray));
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; b = 0; prev = gray; check("gray_reset", gray, 0);
    for (i = 0; i < 40; i = i + 1) begin
      en = (i % 5 != 4); if (en) b = b + 1;
      @(negedge clk);
      for (j = 0; j < 3; j = j + 1) e[j] = b[j] ^ b[j+1];
      e[3] = b[3];
      check("gray", gray, e);
      ones = (gray[0]^prev[0]) + (gray[1]^prev[1]) + (gray[2]^prev[2]) + (gray[3]^prev[3]);
      check("bits_changed", ones, en); prev = gray;
    end
    finish_test;
  end
endmodule
