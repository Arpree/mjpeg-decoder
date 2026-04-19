library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity c_da_2d_dct_v2_0 is
  generic (
    c_operation : integer := 2;
    c_data_width : integer := 12;
    c_data_type : integer := 0;
    c_coeff_width : integer := 15;
    c_internal_width : integer := 15;
    c_clks_per_sample : integer := 12;
    c_precision_control : integer := 2;
    c_result_width : integer := 9;
    c_latency : integer := 99;
    c_row_latency : integer := 18;
    c_col_latency : integer := 15;
    c_shape : integer := 0;
    c_enable_symmetry : integer := 0;
    c_has_reset : integer := 1;
    c_enable_rlocs : integer := 0;
    c_mem_type : integer := 0
  );
  port (
    din : in std_logic_vector(c_data_width-1 downto 0) := (others => '0');
    dout : out std_logic_vector(c_result_width-1 downto 0) := (others => '0');
    nd : in std_logic := '0';
    rfd : out std_logic := '0';
    rdy : out std_logic := '0';
    clk : in std_logic;
    rst : in std_logic := '0'
  );
end entity;

architecture behavioral of c_da_2d_dct_v2_0 is
  signal dout_r : std_logic_vector(c_result_width-1 downto 0) := (others => '0');
  signal rdy_r : std_logic := '0';
begin
  process(clk)
    variable temp : signed(c_result_width-1 downto 0);
  begin
    if rising_edge(clk) then
      if rst = '1' and c_has_reset = 1 then
        dout_r <= (others => '0');
        rdy_r <= '0';
      else
        rdy_r <= nd;
        if nd = '1' then
          temp := resize(signed(din(c_data_width-1 downto c_data_width-c_result_width)), c_result_width);
          dout_r <= std_logic_vector(temp);
        end if;
      end if;
    end if;
  end process;
  dout <= dout_r;
  rdy <= rdy_r;
  rfd <= '1';
end architecture;
