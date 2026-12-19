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

  reg wr_en = 0, rd_en = 0; reg [7:0] din = 0;
  wire [7:0] dout; wire full, empty; wire [2:0] level;
  sync_fifo dut(.clk(clk), .rst(rst), .wr_en(wr_en), .rd_en(rd_en), .din(din),
                .dout(dout), .full(full), .empty(empty), .level(level));
  integer i;
  initial begin
    repeat (2) @(negedge clk);
    rst = 0;
    check("empty_after_reset", empty, 1);
    for (i = 0; i < 4; i = i + 1) begin
      check("full_while_filling", full, 0);
      wr_en = 1; din = 8'hA0 + i; @(negedge clk);
      check("level", level, i + 1);
    end
    check("full", full, 1);
    din = 8'hEE; @(negedge clk);
    check("level_after_overflow", level, 4);
    wr_en = 0;
    for (i = 0; i < 4; i = i + 1) begin
      check("dout", dout, 8'hA0 + i);
      rd_en = 1; @(negedge clk);
    end
    check("empty", empty, 1);
    @(negedge clk); check("level_after_underflow", level, 0);
    rd_en = 0; finish_test;
  end
endmodule
