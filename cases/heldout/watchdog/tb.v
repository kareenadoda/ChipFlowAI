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

  reg kick = 0; wire expired; integer i, m; reg me;
  reg [39:0] kicks = 40'b0010_0001_0000_1000_0000_0000_1000_0000_0000_0000;
  watchdog dut(.clk(clk), .rst(rst), .kick(kick), .expired(expired));
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; m = 0; me = 0;
    for (i = 39; i >= 0; i = i - 1) begin
      kick = kicks[i];
      if (!me) begin if (kick) m = 0; else begin m = m + 1; if (m == 5) me = 1; end end
      @(negedge clk); check("expired", expired, me);
    end
    finish_test;
  end
endmodule
