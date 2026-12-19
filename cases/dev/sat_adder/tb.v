`timescale 1ns/1ps
module tb;
  integer errors = 0;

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

  reg [7:0] a, b; wire [7:0] sum; wire sat; integer i, t;
  sat_adder dut(.a(a), .b(b), .sum(sum), .sat(sat));
  initial begin
    for (i = 0; i < 200; i = i + 1) begin
      if (i == 0) begin a = 200; b = 100; end
      else if (i == 1) begin a = 255; b = 0; end
      else if (i == 2) begin a = 255; b = 1; end
      else begin a = $random; b = $random; end
      t = a + b; #10;
      check("sum", sum, t > 255 ? 255 : t); check("sat", sat, t > 255);
    end
    finish_test;
  end
endmodule
