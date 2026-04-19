library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity blk_mem_gen_v1_1 is
  generic (
    c_has_regceb : integer := 0;
    c_has_regcea : integer := 0;
    c_mem_type : integer := 1;
    c_has_mux_output_regs : integer := 0;
    c_prim_type : integer := 1;
    c_sinita_val : string := "0";
    c_read_width_b : integer := 8;
    c_family : string := "virtex2p";
    c_read_width_a : integer := 8;
    c_disable_warn_bhv_coll : integer := 0;
    c_init_file_name : string := "no_coe_file_loaded";
    c_write_mode_b : string := "WRITE_FIRST";
    c_write_mode_a : string := "WRITE_FIRST";
    c_load_init_file : integer := 0;
    c_write_depth_b : integer := 1024;
    c_write_depth_a : integer := 1024;
    c_has_ssrb : integer := 0;
    c_has_ssra : integer := 0;
    c_addra_width : integer := 10;
    c_addrb_width : integer := 10;
    c_default_data : string := "0";
    c_algorithm : integer := 1;
    c_disable_warn_bhv_range : integer := 0;
    c_has_mem_output_regs : integer := 0;
    c_write_width_b : integer := 8;
    c_write_width_a : integer := 8;
    c_read_depth_b : integer := 1024;
    c_read_depth_a : integer := 1024;
    c_byte_size : integer := 9;
    c_sim_collision_check : string := "ALL";
    c_common_clk : integer := 0;
    c_wea_width : integer := 1;
    c_has_enb : integer := 0;
    c_web_width : integer := 1;
    c_has_ena : integer := 0;
    c_sinitb_val : string := "0";
    c_use_byte_web : integer := 0;
    c_use_byte_wea : integer := 0;
    c_use_default_data : integer := 0;
    c_corename : string := "blk_mem_gen_v1_1"
  );
  port (
    clka : in std_logic;
    dina : in std_logic_vector(c_write_width_a-1 downto 0);
    addra : in std_logic_vector(c_addra_width-1 downto 0);
    wea : in std_logic_vector(c_wea_width-1 downto 0);
    clkb : in std_logic;
    addrb : in std_logic_vector(c_addrb_width-1 downto 0);
    doutb : out std_logic_vector(c_read_width_b-1 downto 0)
  );
end entity;

architecture behavioral of blk_mem_gen_v1_1 is
  type mem_t is array (0 to c_write_depth_a-1) of std_logic_vector(c_write_width_a-1 downto 0);
  shared variable mem : mem_t := (others => (others => '0'));
  signal doutb_r : std_logic_vector(c_read_width_b-1 downto 0) := (others => '0');
begin
  doutb <= doutb_r;

  write_p : process(clka)
    variable a : integer;
  begin
    if rising_edge(clka) then
      a := to_integer(unsigned(addra));
      if a >= 0 and a < c_write_depth_a and wea(0) = '1' then
        mem(a) := dina;
      end if;
    end if;
  end process;

  read_p : process(clkb)
    variable b : integer;
    variable tmp : std_logic_vector(c_write_width_a-1 downto 0);
  begin
    if rising_edge(clkb) then
      b := to_integer(unsigned(addrb));
      if b >= 0 and b < c_write_depth_a then
        tmp := mem(b);
        if c_read_width_b <= c_write_width_a then
          doutb_r <= tmp(c_read_width_b-1 downto 0);
        else
          doutb_r <= (others => '0');
          doutb_r(c_write_width_a-1 downto 0) <= tmp;
        end if;
      else
        doutb_r <= (others => '0');
      end if;
    end if;
  end process;
end architecture;
