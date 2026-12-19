module watchdog (
  input  wire clk,
  input  wire rst,
  input  wire kick,
  output reg  expired
);
  reg [2:0] cnt;

  always @(posedge clk) begin
    if (rst) begin
      cnt     <= 3'd0;
      expired <= 1'b0;
    end else if (kick && cnt != 3'd4) begin
      cnt <= 3'd0;
    end else if (cnt == 3'd4) begin
      expired <= 1'b1;
    end else begin
      cnt <= cnt + 3'd1;
    end
  end
endmodule
