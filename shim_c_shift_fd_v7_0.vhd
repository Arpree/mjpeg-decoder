library ieee;
use ieee.std_logic_1164.all;

entity C_SHIFT_FD_V7_0 is
  generic (
    C_WIDTH : integer := 8;
    C_HAS_D : integer := 1;
    C_HAS_SDOUT : integer := 1;
    C_HAS_CE : integer := 1;
    C_HAS_SCLR : integer := 1
  );
  port (
    LSB_2_MSB : in std_logic := '0';
    SDIN : in std_logic := '0';
    D : in std_logic_vector(C_WIDTH-1 downto 0) := (others => '0');
    P_LOAD : in std_logic := '0';
    CLK : in std_logic := '0';
    CE : in std_logic := '1';
    ACLR : in std_logic := '0';
    ASET : in std_logic := '0';
    AINIT : in std_logic := '0';
    SCLR : in std_logic := '0';
    SSET : in std_logic := '0';
    SINIT : in std_logic := '0';
    SDOUT : out std_logic;
    Q : out std_logic_vector(C_WIDTH-1 downto 0)
  );
end entity;

architecture behavioral of C_SHIFT_FD_V7_0 is
  signal regv : std_logic_vector(C_WIDTH-1 downto 0) := (others => '0');
begin
  process(CLK)
  begin
    if rising_edge(CLK) then
      if SCLR = '1' then
        regv <= (others => '0');
      elsif CE = '1' then
        if P_LOAD = '1' then
          regv <= D;
        else
          regv <= regv(C_WIDTH-2 downto 0) & SDIN;
        end if;
      end if;
    end if;
  end process;

  SDOUT <= regv(C_WIDTH-1);
  Q <= regv;
end architecture;
