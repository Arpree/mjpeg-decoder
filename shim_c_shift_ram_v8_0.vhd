library ieee;
use ieee.std_logic_1164.all;

entity c_shift_ram_v8_0 is
  generic (
    c_width : integer := 8;
    c_depth : integer := 64;
    c_addr_width : integer := 4;
    c_shift_type : integer := 0;
    c_opt_goal : integer := 0;
    c_ainit_val : string := "0000000000000000";
    c_sinit_val : string := "0000000000000000";
    c_default_data : string := "00000000";
    c_default_data_radix : integer := 1;
    c_has_a : integer := 0;
    c_has_ce : integer := 1
    c_reg_last_bit : integer := 0;
    c_sync_priority : integer := 1;
    c_sync_enable : integer := 0;
    c_has_aclr : integer := 0;
    c_has_aset : integer := 0;
    c_has_ainit : integer := 0;
    c_has_sclr : integer := 0;
    c_has_sset : integer := 0;
    c_has_sinit : integer := 0;
    c_mem_init_file : string := "init.mif";
    c_elaboration_dir : string := "./";
    c_mem_init_radix : integer := 1;
    c_generate_mif : integer := 0;
    c_read_mif : integer := 0;
    c_enable_rlocs : integer := 0
  );
  port (
    a : in std_logic_vector(c_addr_width-1 downto 0) := (others => '0');
    d : in std_logic_vector(c_width-1 downto 0) := (others => '0');
    clk : in std_logic := '0';
    ce : in std_logic := '1';
    aclr : in std_logic := '0';
    aset : in std_logic := '0';
    ainit : in std_logic := '0';
    sclr : in std_logic := '0';
    sset : in std_logic := '0';
    sinit : in std_logic := '0';
    q : out std_logic_vector(c_width-1 downto 0)
  );
end entity;

architecture behavioral of c_shift_ram_v8_0 is
  type mem_t is array (0 to c_depth-1) of std_logic_vector(c_width-1 downto 0);
  signal mem : mem_t := (others => (others => '0'));
begin
  process(clk)
  begin
    if rising_edge(clk) then
      if ce = '1' then
        mem(0) <= d;
        for i in 1 to c_depth-1 loop
          mem(i) <= mem(i-1);
        end loop;
      end if;
    end if;
  end process;
  q <= mem(c_depth-1);
end architecture;
