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

  reg [1:0] req = 0; wire [1:0] grant;
  rr_arbiter dut(.clk(clk), .rst(rst), .req(req), .grant(grant));
  integer i; reg last; reg [1:0] e; reg [1:0] r;
  initial begin
    repeat (2) @(negedge clk);
    rst = 0; last = 1;
    for (i = 0; i < 60; i = i + 1) begin
      r = (i < 8) ? 2'b11 : $random; req = r;
      case (r)
        0: e = 0; 1: begin e = 1; last = 0; end 2: begin e = 2; last = 1; end
        3: begin e = last ? 1 : 2; last = ~last; end
      endcase
      @(negedge clk);
      check("grant", grant, e);
    end
    finish_test;
  end
endmodule
