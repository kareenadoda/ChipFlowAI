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

  reg din = 0; wire found;
  seq_detect_1011 dut(.clk(clk), .rst(rst), .din(din), .found(found));
  reg [31:0] bits = 32'b1011_0110_1110_1101_1001_0111_0110_1011;
  reg [3:0] h; integer i;
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; h = 0;
    for (i = 31; i >= 0; i = i - 1) begin
      din = bits[i]; h = {h[2:0], din};
      @(negedge clk);
      check("found", found, h == 4'b1011);
    end
    finish_test;
  end
endmodule
