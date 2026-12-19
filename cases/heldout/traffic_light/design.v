module traffic_light (
  input  wire       clk,
  input  wire       rst,
  output reg  [1:0] light
);
  localparam RED = 2'd0, GREEN = 2'd1, YELLOW = 2'd2;
  reg [2:0] timer;

  always @(posedge clk) begin
    if (rst) begin
      light <= RED;
      timer <= 3'd0;
    end else begin
      timer <= timer + 3'd1;
      case (light)
        RED:     if (timer == 3'd3) begin light <= GREEN; timer <= 3'd0; end
        GREEN:   if (timer == 3'd4) begin light <= RED; timer <= 3'd0; end
        YELLOW:  if (timer == 3'd1) begin light <= RED; timer <= 3'd0; end
        default: begin light <= RED; timer <= 3'd0; end
      endcase
    end
  end
endmodule
