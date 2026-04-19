library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity blk_mem_gen_v1_1_sp_qt is
  generic (
    c_has_regceb : integer := 0;
    c_has_regcea : integer := 0;
    c_mem_type : integer := 0;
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
    c_write_depth_b : integer := 2048;
    c_write_depth_a : integer := 2048;
    c_has_ssrb : integer := 0;
    c_has_ssra : integer := 0;
    c_addra_width : integer := 11;
    c_addrb_width : integer := 11;
    c_default_data : string := "0";
    c_algorithm : integer := 1;
    c_disable_warn_bhv_range : integer := 0;
    c_has_mem_output_regs : integer := 0;
    c_write_width_b : integer := 8;
    c_write_width_a : integer := 8;
    c_read_depth_b : integer := 2048;
    c_read_depth_a : integer := 2048;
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
    douta : out std_logic_vector(c_read_width_a-1 downto 0)
  );
end entity;

architecture behavioral of blk_mem_gen_v1_1_sp_qt is
  type mem_t is array (0 to c_write_depth_a-1) of std_logic_vector(c_write_width_a-1 downto 0);
  shared variable mem : mem_t := (others => (others => '0'));
  signal douta_r : std_logic_vector(c_read_width_a-1 downto 0) := (others => '0');
begin
  douta <= douta_r;

  process(clka)
    variable a : integer;
    variable tmp : std_logic_vector(c_write_width_a-1 downto 0);
  begin
    if rising_edge(clka) then
      a := to_integer(unsigned(addra));
      if a >= 0 and a < c_write_depth_a then
        if wea(0) = '1' then
          mem(a) := dina;
        end if;
        tmp := mem(a);
        if c_read_width_a <= c_write_width_a then
          douta_r <= tmp(c_read_width_a-1 downto 0);
        else
          douta_r <= (others => '0');
          douta_r(c_write_width_a-1 downto 0) <= tmp;
        end if;
      else
        douta_r <= (others => '0');
      end if;
    end if;
  end process;
end architecture;
