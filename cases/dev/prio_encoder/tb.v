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

  reg [3:0] req; wire [1:0] idx; wire valid; integer i, e;
  prio_encoder dut(.req(req), .idx(idx), .valid(valid));
  initial begin
    for (i = 0; i < 16; i = i + 1) begin
      req = i; #10;
      e = req[3] ? 3 : req[2] ? 2 : req[1] ? 1 : 0;
      if (idx !== e) $display("  note: req=%b", req);
      check("idx", idx, e); check("valid", valid, i != 0);
    end
    finish_test;
  end
endmodule
