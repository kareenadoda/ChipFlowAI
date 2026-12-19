module uart_tx (
  input  wire       clk,
  input  wire       rst,
  input  wire       start,
  input  wire [7:0] data,
  output reg        tx,
  output reg        busy
);
  reg [3:0] idx;
  reg [7:0] hold;

  always @(posedge clk) begin
    if (rst) begin
      tx   <= 1'b1;
      busy <= 1'b0;
      idx  <= 4'd0;
      hold <= 8'd0;
    end else if (!busy) begin
      if (start) begin
        tx   <= 1'b0;
        busy <= 1'b1;
        hold <= data;
        idx  <= 4'd0;
      end
    end else if (idx < 4'd8) begin
      tx   <= hold[3'd7 - idx[2:0]];
      idx  <= idx + 4'd1;
    end else if (idx == 4'd8) begin
      tx   <= 1'b1;
      idx  <= idx + 4'd1;
    end else begin
      busy <= 1'b0;
    end
  end
endmodule
