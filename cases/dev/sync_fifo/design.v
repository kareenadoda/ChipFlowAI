module sync_fifo (
  input  wire       clk,
  input  wire       rst,
  input  wire       wr_en,
  input  wire       rd_en,
  input  wire [7:0] din,
  output wire [7:0] dout,
  output wire       full,
  output wire       empty,
  output reg  [2:0] level
);
  reg [7:0] mem [0:3];
  reg [1:0] wptr, rptr;

  wire do_wr = wr_en && !full;
  wire do_rd = rd_en && !empty;

  assign full  = (level == 3'd3);
  assign empty = (level == 3'd0);
  assign dout  = mem[rptr];

  always @(posedge clk) begin
    if (rst) begin
      wptr  <= 2'd0;
      rptr  <= 2'd0;
      level <= 3'd0;
    end else begin
      if (do_wr) begin
        mem[wptr] <= din;
        wptr <= wptr + 2'd1;
      end
      if (do_rd)
        rptr <= rptr + 2'd1;
      level <= level + {2'b00, do_wr} - {2'b00, do_rd};
    end
  end
endmodule
