module debouncer (
  input  wire clk,
  input  wire rst,
  input  wire noisy,
  output reg  clean
);
  reg [2:0] cnt;

  always @(posedge clk) begin
    if (rst) begin
      clean <= 1'b0;
      cnt   <= 3'd0;
    end else if (noisy == clean) begin
      cnt   <= cnt;
    end else if (cnt == 3'd3) begin
      clean <= noisy;
      cnt   <= 3'd0;
    end else begin
      cnt <= cnt + 3'd1;
    end
  end
endmodule
