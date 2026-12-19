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

  reg push = 0, pop = 0; reg [7:0] din = 0; wire [7:0] top; wire [2:0] depth; integer i;
  lifo_stack dut(.clk(clk), .rst(rst), .push(push), .pop(pop), .din(din), .top(top), .depth(depth));
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; push = 1;
    for (i = 0; i < 4; i = i + 1) begin
      din = 8'h30 + i; @(negedge clk);
      check("depth", depth, i + 1); check("top_after_push", top, 8'h30 + i);
    end
    din = 8'hFF; @(negedge clk); check("depth_when_full", depth, 4); check("top_when_full", top, 8'h33);
    push = 0; pop = 1;
    for (i = 3; i > 0; i = i - 1) begin
      @(negedge clk); check("depth", depth, i); check("top_after_pop", top, 8'h30 + i - 1);
    end
    @(negedge clk); check("depth", depth, 0);
    @(negedge clk); check("depth_when_empty", depth, 0);
    finish_test;
  end
endmodule
