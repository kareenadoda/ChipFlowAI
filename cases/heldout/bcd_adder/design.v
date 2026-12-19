module bcd_adder (
  input  wire [3:0] a,
  input  wire [3:0] b,
  input  wire       cin,
  output wire [3:0] digit,
  output wire       cout
);
  wire [4:0] raw   = a + b + cin;
  wire [4:0] fixed = raw + 5'd6;

  assign cout  = raw[4];
  assign digit = cout ? fixed[3:0] : raw[3:0];
endmodule
