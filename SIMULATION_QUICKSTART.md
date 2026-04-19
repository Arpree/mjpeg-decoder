# JPEG Simulation Quickstart

## What this gives you

This demo runs the included `jpeg_testbench.vhd` in Questa/ModelSim, saves a waveform database, captures the decoder RGB stream to a log file, and builds a preview PNG you can show to others.

Important note:

This repository uses legacy Xilinx generated cores from the EDK/ISE 8.2 era. The script already compiles the available Xilinx libraries automatically, but a full simulation still requires the exact matching core models for this design. If they are missing, the script stops with a clear message showing what still needs to be installed or regenerated.

## One-command run

Open PowerShell in:

`C:\Users\ArPre\Downloads\mjpeg-decoder_latest`

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_jpeg_simulation.ps1
```

## Output files

The script writes everything into:

`C:\Users\ArPre\Downloads\mjpeg-decoder_latest\sim_work`

Important outputs:

- `jpeg_testbench.wlf` : waveform database for Questa/ModelSim
- `lena_rgb.log` : decoded RGB values emitted by the testbench
- `lena_decoded_preview.png` : preview image reconstructed from the simulation log
- `compile_and_run.log` : compile and run transcript

## How to present it professionally

1. Run the script once before your demo.
2. Open `sim_work\lena_decoded_preview.png` to show that the decoder produced image data.
3. Open the waveform file in Questa/ModelSim to show signals such as `Clk`, `wea`, `jpeg_ready`, `jpeg_eoi`, `fifo_sim32_wea`, and `data`.
4. Explain that the testbench feeds JPEG bytes from `data\lena.jpg` into the decoder and logs RGB output through `fifo_sim32`.

## Suggested explanation

This is a behavioral simulation of the JPEG decoder core inside the FPGA project. The testbench reads a real JPEG file, sends it into the VHDL decoder pipeline, and records the decoded RGB stream. The resulting waveform proves control and data movement, while the generated PNG gives a visual artifact that is easy to explain during a review or presentation.

## Current blocker on this machine

The local machine has working Questa plus legacy Xilinx tools, and the script already compiles the available `unisim` and `XilinxCoreLib` libraries automatically. The remaining blocker is that the installed Xilinx library set does not include some exact generated core models referenced by this project, such as:

- `fifo_generator_v2_3`
- `blk_mem_gen_v1_1`
- `mult_gen_v8_0`

Once the matching Xilinx 8.2 libraries are present, the same command can be used again without changing the flow.

## If you want to inspect waveforms manually

Open Questa/ModelSim and load:

`C:\Users\ArPre\Downloads\mjpeg-decoder_latest\sim_work\jpeg_testbench.wlf`

Then inspect the main testbench and decoder signals.
