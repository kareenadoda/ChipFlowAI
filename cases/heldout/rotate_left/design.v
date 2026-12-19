module rotate_left (
  input  wire [7:0] d,
  input  wire [2:0] amt,
  output wire [7:0] q
);
  wire [3:0] back = 4'd7 - {1'b0, amt};

  assign q = (d << amt) | (d >> back);
endmodule
