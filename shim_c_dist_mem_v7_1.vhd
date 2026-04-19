library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity C_DIST_MEM_V7_1 is
  generic (
    C_ADDR_WIDTH : integer := 8;
    C_WIDTH : integer := 8;
    C_DEPTH : integer := 256;
    C_HAS_CLK : integer := 1;
    C_HAS_D : integer := 1;
    C_HAS_DPO : integer := 1;
    C_HAS_DPRA : integer := 1;
    C_HAS_WE : integer := 1;
    C_HAS_SPO : integer := 1
  );
  port (
    A : in std_logic_vector(C_ADDR_WIDTH-1 downto 0) := (others => '0');
    D : in std_logic_vector(C_WIDTH-1 downto 0) := (others => '0');
    DPRA : in std_logic_vector(C_ADDR_WIDTH-1 downto 0) := (others => '0');
    SPRA : in std_logic_vector(C_ADDR_WIDTH-1 downto 0) := (others => '0');
    CLK : in std_logic := '0';
    WE : in std_logic := '0';
    I_CE : in std_logic := '1';
    RD_EN : in std_logic := '0';
    QSPO_CE : in std_logic := '1';
    QDPO_CE : in std_logic := '1';
    QDPO_CLK : in std_logic := '0';
    QSPO_RST : in std_logic := '0';
    QDPO_RST : in std_logic := '0';
    QSPO_SRST : in std_logic := '0';
    QDPO_SRST : in std_logic := '0';
    SPO : out std_logic_vector(C_WIDTH-1 downto 0);
    DPO : out std_logic_vector(C_WIDTH-1 downto 0);
    QSPO : out std_logic_vector(C_WIDTH-1 downto 0);
    QDPO : out std_logic_vector(C_WIDTH-1 downto 0)
  );
end entity;

architecture behavioral of C_DIST_MEM_V7_1 is
  type mem_t is array (0 to C_DEPTH-1) of std_logic_vector(C_WIDTH-1 downto 0);
  shared variable mem : mem_t := (others => (others => '0'));
begin
  process(CLK)
    variable a_i : integer;
  begin
    if rising_edge(CLK) then
      a_i := to_integer(unsigned(A));
      if a_i >= 0 and a_i < C_DEPTH and WE = '1' then
        mem(a_i) := D;
      end if;
    end if;
  end process;

  process(A, DPRA)
    variable a_i : integer;
    variable d_i : integer;
  begin
    a_i := to_integer(unsigned(A));
    d_i := to_integer(unsigned(DPRA));
    if a_i >= 0 and a_i < C_DEPTH then
      SPO <= mem(a_i);
    else
      SPO <= (others => '0');
    end if;
    if d_i >= 0 and d_i < C_DEPTH then
      DPO <= mem(d_i);
    else
      DPO <= (others => '0');
    end if;
    QSPO <= (others => '0');
    QDPO <= (others => '0');
  end process;
end architecture;
