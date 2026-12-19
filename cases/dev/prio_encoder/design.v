module prio_encoder (
  input  wire [3:0] req,
  output reg  [1:0] idx,
  output wire       valid
);
  assign valid = |req;

  always @(*) begin
    casez (req)
      4'b???1: idx = 2'd0;
      4'b??10: idx = 2'd1;
      4'b?100: idx = 2'd2;
      4'b1000: idx = 2'd3;
      default: idx = 2'd0;
    endcase
  end
endmodule
