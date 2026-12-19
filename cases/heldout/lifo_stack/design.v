module lifo_stack (
  input  wire       clk,
  input  wire       rst,
  input  wire       push,
  input  wire       pop,
  input  wire [7:0] din,
  output wire [7:0] top,
  output reg  [2:0] depth
);
  reg  [7:0] mem [0:3];
  wire [1:0] top_idx = depth[1:0];

  assign top = mem[top_idx];

  always @(posedge clk) begin
    if (rst)
      depth <= 3'd0;
    else if (push && depth != 3'd4) begin
      mem[depth[1:0]] <= din;
      depth <= depth + 3'd1;
    end else if (pop && depth != 3'd0)
      depth <= depth - 3'd1;
  end
endmodule
