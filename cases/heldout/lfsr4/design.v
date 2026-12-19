module lfsr4 (
  input  wire       clk,
  input  wire       rst,
  output reg  [3:0] state
);
  wire feedback = state[3] ^ state[1];

  always @(posedge clk) begin
    if (rst) state <= 4'b0001;
    else     state <= {state[2:0], feedback};
  end
endmodule
