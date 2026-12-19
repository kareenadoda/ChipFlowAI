module register_file (
  input  wire       clk,
  input  wire       we,
  input  wire [1:0] waddr,
  input  wire [7:0] wdata,
  input  wire [1:0] raddr,
  output wire [7:0] rdata
);
  reg [7:0] regs [0:3];
  integer i;

  initial for (i = 0; i < 4; i = i + 1) regs[i] = 8'd0;

  assign rdata = regs[raddr];

  always @(posedge clk) begin
    if (we)
      regs[waddr] <= wdata;
  end
endmodule
