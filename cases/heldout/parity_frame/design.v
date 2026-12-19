module parity_frame (
  input  wire clk,
  input  wire rst,
  input  wire first,
  input  wire din,
  output reg  odd
);
  always @(posedge clk) begin
    if (rst)
      odd <= 1'b0;
    else if (first)
      odd <= 1'b0;
    else
      odd <= odd ^ din;
  end
endmodule
