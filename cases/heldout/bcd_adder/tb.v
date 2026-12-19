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

  reg [3:0] a, b; reg cin; wire [3:0] digit; wire cout; integer i, j, k, t;
  bcd_adder dut(.a(a), .b(b), .cin(cin), .digit(digit), .cout(cout));
  initial begin
    for (i = 0; i < 10; i = i + 1) for (j = 0; j < 10; j = j + 1) for (k = 0; k < 2; k = k + 1) begin
      a = i; b = j; cin = k; t = i + j + k; #10;
      if (digit !== t % 10) $display("  note: a=%0d b=%0d cin=%0d", a, b, cin);
      check("digit", digit, t % 10); check("cout", cout, t / 10);
    end
    finish_test;
  end
endmodule
