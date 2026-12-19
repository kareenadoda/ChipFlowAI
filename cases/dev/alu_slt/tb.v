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

  reg [7:0] a, b; reg [2:0] op; wire [7:0] y; wire zero;
  alu_slt dut(.a(a), .b(b), .op(op), .y(y), .zero(zero));
  integer i; reg [7:0] e;
  reg signed [7:0] sa, sb;
  initial begin
    for (i = 0; i < 400; i = i + 1) begin
      a = $random; b = $random; op = i % 8; sa = a; sb = b;
      case (op)
        0: e = a + b; 1: e = a - b; 2: e = a & b; 3: e = a | b; 4: e = a ^ b;
        5: e = (sa < sb); default: e = 0;
      endcase
      #10;
      if (op == 5 && y !== e) $display("  note: op=5 a=0x%0h b=0x%0h", a, b);
      check(op == 5 ? "y_op5" : "y", y, e); check("zero", zero, e == 0);
    end
    finish_test;
  end
endmodule
