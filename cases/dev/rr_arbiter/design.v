module rr_arbiter (
  input  wire       clk,
  input  wire       rst,
  input  wire [1:0] req,
  output reg  [1:0] grant
);
  reg last;

  always @(posedge clk) begin
    if (rst) begin
      grant <= 2'b00;
      last  <= 1'b1;
    end else begin
      case (req)
        2'b00: grant <= 2'b00;
        2'b01: begin grant <= 2'b01; last <= 1'b0; end
        2'b10: begin grant <= 2'b10; last <= 1'b1; end
        2'b11: begin
          grant <= last ? 2'b01 : 2'b10;
          last  <= last;
        end
      endcase
    end
  end
endmodule
