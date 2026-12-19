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

  reg start = 0; reg [7:0] data = 0; wire tx, busy;
  uart_tx dut(.clk(clk), .rst(rst), .start(start), .data(data), .tx(tx), .busy(busy));
  integer n, i; reg [7:0] v, rx;
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; check("idle_tx", tx, 1);
    for (n = 0; n < 6; n = n + 1) begin
      v = 8'h53 + n * 29; data = v; start = 1; @(negedge clk);
      start = 0; data = 8'hxx;
      check("start_bit", tx, 0); check("busy", busy, 1);
      for (i = 0; i < 8; i = i + 1) begin @(negedge clk); rx[i] = tx; end
      check("received_byte", rx, v);
      @(negedge clk); check("stop_bit", tx, 1);
      @(negedge clk); check("busy_done", busy, 0);
    end
    finish_test;
  end
endmodule
