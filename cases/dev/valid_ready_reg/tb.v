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

  reg in_valid = 0, out_ready = 0; reg [7:0] in_data = 0;
  wire in_ready, out_valid; wire [7:0] out_data;
  valid_ready_reg dut(.clk(clk), .rst(rst), .in_valid(in_valid), .in_ready(in_ready), .in_data(in_data),
                      .out_valid(out_valid), .out_ready(out_ready), .out_data(out_data));
  integer i; reg mv; reg [7:0] md;
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; mv = 0; md = 0;
    for (i = 0; i < 80; i = i + 1) begin
      in_valid = (i == 0) || (i > 5 && $random); in_data = i + 8'h10;
      out_ready = (i > 3) && $random;
      #1 check("in_ready", in_ready, !mv || out_ready);
      if (in_valid && (!mv || out_ready)) begin mv = 1; md = in_data; end
      else if (out_ready) mv = 0;
      @(negedge clk);
      check("out_valid", out_valid, mv);
      if (mv) check("out_data", out_data, md);
    end
    finish_test;
  end
endmodule
