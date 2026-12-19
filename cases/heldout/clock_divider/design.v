module clock_divider (
  input  wire clk,
  input  wire rst,
  output reg  slow
);
  reg [2:0] cnt;

  always @(posedge clk) begin
    if (rst) begin
      cnt  <= 3'd0;
      slow <= 1'b0;
    end else if (cnt == 3'd3) begin
      cnt  <= 3'd0;
      slow <= ~slow;
    end else begin
      cnt <= cnt + 3'd1;
    end
  end
endmodule
