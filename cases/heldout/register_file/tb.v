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

  reg we = 0; reg [1:0] waddr = 0, raddr = 0; reg [7:0] wdata = 0; wire [7:0] rdata;
  reg [7:0] m [0:3]; integer i;
  register_file dut(.clk(clk), .we(we), .waddr(waddr), .wdata(wdata), .raddr(raddr), .rdata(rdata));
  initial begin
    for (i = 0; i < 4; i = i + 1) m[i] = 0;
    @(negedge clk);
    for (i = 0; i < 60; i = i + 1) begin
      we = (i % 4 != 3); waddr = $random; wdata = $random; raddr = $random;
      #1 check(raddr == 0 ? "rdata_r0" : "rdata", rdata, m[raddr]);
      if (we && waddr != 0) m[waddr] = wdata;
      @(negedge clk); raddr = i; #1 check(raddr == 0 ? "rdata_r0" : "rdata", rdata, m[raddr]);
    end
    finish_test;
  end
endmodule
