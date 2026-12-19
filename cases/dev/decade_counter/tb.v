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

  reg en = 0; wire [3:0] count; wire tc;
  decade_counter dut(.clk(clk), .rst(rst), .en(en), .count(count), .tc(tc));
  integer i, model;
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; model = 0;
    for (i = 0; i < 60; i = i + 1) begin
      en = (i % 7 != 3);
      #1 check("tc", tc, en && model == 9);
      @(posedge clk); if (en) model = (model + 1) % 10;
      @(negedge clk); check("count", count, model);
    end
    finish_test;
  end
endmodule
