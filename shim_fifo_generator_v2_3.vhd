library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity fifo_generator_v2_3 is
  generic (
    c_wr_response_latency : integer := 1;
    c_has_rd_data_count : integer := 0;
    c_din_width : integer := 8;
    c_has_wr_data_count : integer := 0;
    c_implementation_type : integer := 2;
    c_family : string := "virtex2p";
    c_has_wr_rst : integer := 0;
    c_underflow_low : integer := 0;
    c_has_meminit_file : integer := 0;
    c_has_overflow : integer := 0;
    c_preload_latency : integer := 0;
    c_dout_width : integer := 8;
    c_rd_depth : integer := 16;
    c_default_value : string := "BlankString";
    c_mif_file_name : string := "BlankString";
    c_has_underflow : integer := 0;
    c_has_rd_rst : integer := 0;
    c_has_almost_full : integer := 0;
    c_has_rst : integer := 1;
    c_data_count_width : integer := 2;
    c_has_wr_ack : integer := 0;
    c_wr_ack_low : integer := 0;
    c_common_clock : integer := 0;
    c_rd_pntr_width : integer := 4;
    c_has_almost_empty : integer := 0;
    c_rd_data_count_width : integer := 2;
    c_enable_rlocs : integer := 0;
    c_wr_pntr_width : integer := 4;
    c_overflow_low : integer := 0;
    c_prog_empty_type : integer := 0;
    c_optimization_mode : integer := 0;
    c_wr_data_count_width : integer := 2;
    c_preload_regs : integer := 1;
    c_dout_rst_val : string := "0";
    c_has_data_count : integer := 0;
    c_prog_full_thresh_negate_val : integer := 0;
    c_wr_depth : integer := 16;
    c_prog_empty_thresh_negate_val : integer := 0;
    c_prog_empty_thresh_assert_val : integer := 0;
    c_has_valid : integer := 1;
    c_init_wr_pntr_val : integer := 0;
    c_prog_full_thresh_assert_val : integer := 0;
    c_use_fifo16_flags : integer := 0;
    c_has_backup : integer := 0;
    c_valid_low : integer := 0;
    c_prim_fifo_type : integer := 0;
    c_count_type : integer := 0;
    c_prog_full_type : integer := 0;
    c_memory_type : integer := 1
  );
  port (
    din : in std_logic_vector(c_din_width-1 downto 0);
    rd_clk : in std_logic;
    rd_en : in std_logic;
    rst : in std_logic;
    wr_clk : in std_logic;
    wr_en : in std_logic;
    almost_empty : out std_logic;
    almost_full : out std_logic;
    dout : out std_logic_vector(c_dout_width-1 downto 0);
    empty : out std_logic;
    full : out std_logic;
    valid : out std_logic
  );
end entity;

architecture behavioral of fifo_generator_v2_3 is
  subtype word_t is std_logic_vector(c_din_width-1 downto 0);
  type mem_t is array (0 to c_wr_depth-1) of word_t;
  shared variable mem : mem_t := (others => (others => '0'));
  shared variable wr_ptr : integer := 0;
  shared variable rd_ptr : integer := 0;
  shared variable count_words : integer := 0;
  shared variable sub_index : integer := 0;
  signal dout_r : std_logic_vector(c_dout_width-1 downto 0) := (others => '0');
  signal valid_r : std_logic := '0';

  function min_int(a : integer; b : integer) return integer is
  begin
    if a < b then
      return a;
    end if;
    return b;
  end function;

  function max_int(a : integer; b : integer) return integer is
  begin
    if a > b then
      return a;
    end if;
    return b;
  end function;

begin
  dout <= dout_r;
  valid <= valid_r;

  wr_p : process(wr_clk, rst)
  begin
    if rst = '1' and c_has_rst = 1 then
      wr_ptr := 0;
      count_words := 0;
    elsif rising_edge(wr_clk) then
      if wr_en = '1' and count_words < c_wr_depth then
        mem(wr_ptr) := din;
        wr_ptr := (wr_ptr + 1) mod c_wr_depth;
        count_words := min_int(count_words + 1, c_wr_depth);
      end if;
    end if;
  end process;

  rd_p : process(rd_clk, rst)
    variable current_word : word_t;
    variable hi : integer;
    variable lo : integer;
    variable chunks_per_word : integer;
  begin
    if rst = '1' and c_has_rst = 1 then
      rd_ptr := 0;
      sub_index := 0;
      dout_r <= (others => '0');
      valid_r <= '0';
    elsif rising_edge(rd_clk) then
      valid_r <= '0';
      chunks_per_word := c_din_width / c_dout_width;
      if rd_en = '1' and count_words > 0 then
        current_word := mem(rd_ptr);
        hi := c_din_width - 1 - (sub_index * c_dout_width);
        lo := hi - c_dout_width + 1;
        dout_r <= current_word(hi downto lo);
        valid_r <= '1';

        if sub_index = chunks_per_word - 1 then
          sub_index := 0;
          rd_ptr := (rd_ptr + 1) mod c_wr_depth;
          count_words := count_words - 1;
        else
          sub_index := sub_index + 1;
        end if;
      end if;
    end if;
  end process;

  status_p : process(wr_clk, rd_clk, rst)
    variable total_read_units : integer;
    variable chunks_per_word : integer;
  begin
    chunks_per_word := max_int(1, c_din_width / c_dout_width);
    total_read_units := count_words * chunks_per_word;
    if total_read_units = 0 then
      empty <= '1';
    else
      empty <= '0';
    end if;
    if count_words >= c_wr_depth then
      full <= '1';
    else
      full <= '0';
    end if;
    if total_read_units <= 1 then
      almost_empty <= '1';
    else
      almost_empty <= '0';
    end if;
    if count_words >= max_int(0, c_wr_depth - 1) then
      almost_full <= '1';
    else
      almost_full <= '0';
    end if;
  end process;
end architecture;
