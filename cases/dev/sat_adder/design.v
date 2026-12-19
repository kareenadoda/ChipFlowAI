module sat_adder (
  input  wire [7:0] a,
  input  wire [7:0] b,
  output wire [7:0] sum,
  output wire       sat
);
  wire [7:0] full_sum = a + b;

  assign sat = (full_sum > 8'd255);
  assign sum = sat ? 8'd255 : full_sum[7:0];
endmodule
