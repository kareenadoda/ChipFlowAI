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

  reg noisy = 0; wire clean; integer i, run; reg m;
  debouncer dut(.clk(clk), .rst(rst), .noisy(noisy), .clean(clean));
  reg [39:0] seq = 40'b0101_0110_1110_1111_1011_0100_1000_0100_0110_0000;
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; m = 0; run = 0;
    for (i = 39; i >= 0; i = i - 1) begin
      noisy = seq[i];
      if (noisy == m) run = 0;
      else begin run = run + 1; if (run == 4) begin m = noisy; run = 0; end end
      @(negedge clk);
      check("clean", clean, m);
    end
    finish_test;
  end
endmodule
