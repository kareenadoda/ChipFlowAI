module valid_ready_reg (
  input  wire       clk,
  input  wire       rst,
  input  wire       in_valid,
  output wire       in_ready,
  input  wire [7:0] in_data,
  output reg        out_valid,
  input  wire       out_ready,
  output reg  [7:0] out_data
);
  assign in_ready = !out_valid || out_ready;

  always @(posedge clk) begin
    if (rst) begin
      out_valid <= 1'b0;
      out_data  <= 8'd0;
    end else if (in_valid && in_ready) begin
      out_valid <= 1'b1;
      out_data  <= in_data;
    end else if (out_valid) begin
      out_valid <= 1'b0;
    end
  end
endmodule
