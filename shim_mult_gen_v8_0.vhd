library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity mult_gen_v8_0 is
  generic (
    c_a_type : integer := 0;
    c_mem_type : integer := 0;
    c_has_sclr : integer := 0;
    c_has_q : integer := 0;
    c_reg_a_b_inputs : integer := 0;
    c_has_o : integer := 1;
    c_family : string := "virtex2p";
    bram_addr_width : integer := 0;
    c_v2_speed : integer := 0;
    c_baat : integer := 0;
    c_output_hold : integer := 0;
    c_b_constant : integer := 0;
    c_has_loadb : integer := 0;
    c_has_b : integer := 0;
    c_use_luts : integer := 0;
    c_has_rdy : integer := 0;
    c_has_nd : integer := 0;
    c_pipeline : integer := 0;
    c_has_a_signed : integer := 0;
    c_b_type : integer := 1;
    c_standalone : integer := 0;
    c_sqm_type : integer := 0;
    c_b_value : string := "1010";
    c_enable_rlocs : integer := 0;
    c_mult_type : integer := 6;
    c_has_aclr : integer := 0;
    c_mem_init_prefix : string := "mgv8";
    c_has_load_done : integer := 0;
    c_has_swapb : integer := 0;
    c_out_width : integer := 20;
    c_b_width : integer := 8;
    c_a_width : integer := 12;
    c_has_rfd : integer := 0;
    c_sync_enable : integer := 0;
    c_has_ce : integer := 0;
    c_stack_adders : integer := 0;
    c_elaboration_dir : string := "./";
    c_xdevicefamily : string := "virtex2p"
  );
  port (
    a : in std_logic_vector(c_a_width-1 downto 0);
    b : in std_logic_vector(c_b_width-1 downto 0);
    o : out std_logic_vector(c_out_width-1 downto 0)
  );
end entity;

architecture behavioral of mult_gen_v8_0 is
begin
  o <= std_logic_vector(resize(unsigned(a) * unsigned(b), c_out_width));
end architecture;
