from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"C:\Users\ArPre\Downloads\mjpeg-decoder_latest")
TRUNK = ROOT / "mjpeg-decoder" / "trunk"
OUTPUT_DOC = ROOT / "MJPEG_Decoder_Project_Report_Hierarchy_Timing.docx"
OUTPUT_IMG = ROOT / "mjpeg_decoder_architecture.png"
TIMING_IMG_1 = ROOT / "mjpeg_decoder_timing_control.png"
TIMING_IMG_2 = ROOT / "mjpeg_decoder_timing_stream.png"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)


def get_font(size):
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_box(draw, xy, text, fill, outline, font, text_fill=(20, 20, 20)):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=18, fill=fill, outline=outline, width=3)
    lines = text.split("\n")
    line_heights = []
    widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        widths.append(bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])
    total_height = sum(line_heights) + (len(lines) - 1) * 6
    current_y = y1 + ((y2 - y1) - total_height) / 2
    for i, line in enumerate(lines):
        width = widths[i]
        draw.text((x1 + ((x2 - x1) - width) / 2, current_y), line, font=font, fill=text_fill)
        current_y += line_heights[i] + 6


def arrow(draw, start, end, fill=(60, 60, 60), width=5):
    draw.line([start, end], fill=fill, width=width)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        sign = 1 if ex >= sx else -1
        points = [(ex, ey), (ex - 16 * sign, ey - 8), (ex - 16 * sign, ey + 8)]
    else:
        sign = 1 if ey >= sy else -1
        points = [(ex, ey), (ex - 8, ey - 16 * sign), (ex + 8, ey - 16 * sign)]
    draw.polygon(points, fill=fill)


def make_diagram():
    img = Image.new("RGB", (1600, 980), (248, 246, 240))
    draw = ImageDraw.Draw(img)
    title_font = get_font(34)
    box_font = get_font(24)
    small_font = get_font(20)

    draw.text((60, 35), "MJPEG Decoder FPGA Architecture", font=title_font, fill=(34, 34, 34))
    draw.text(
        (60, 85),
        "Xilinx Virtex-II Pro / PPC405 / DDR / Custom myipif Peripheral / VGA Output",
        font=small_font,
        fill=(88, 88, 88),
    )

    boxes = {
        "host": (70, 180, 360, 310),
        "uart": (70, 390, 360, 500),
        "ppc": (450, 150, 760, 280),
        "ddr": (450, 360, 760, 490),
        "myipif": (870, 150, 1230, 280),
        "jpeg": (870, 360, 1230, 500),
        "vga": (1290, 360, 1530, 500),
        "display": (1290, 180, 1530, 290),
    }

    draw_box(draw, boxes["host"], "MJPEG File / AVI\nImage or Video Source", "#fbe3c2", "#c98b3b", box_font)
    draw_box(draw, boxes["uart"], "UART Console\nControl Commands", "#d9ecff", "#5089c6", box_font)
    draw_box(draw, boxes["ppc"], "PPC405 Software\nTestApp_Peripheral.c\nWrites control register", "#f5d6e6", "#b05b8c", box_font)
    draw_box(draw, boxes["ddr"], "DDR SDRAM\nStores MJPEG stream\nRead in 32-bit words", "#d8f0dc", "#5c9a64", box_font)
    draw_box(draw, boxes["myipif"], "Custom OPB Peripheral\nmyipif.vhd\nBus interface + flow control", "#fff0c9", "#c5a031", box_font)
    draw_box(draw, boxes["jpeg"], "JPEG Decoder Pipeline\nheader -> Huffman -> dequantize\nIDCT -> upsampling -> RGB", "#ffe0d5", "#c86f49", box_font)
    draw_box(draw, boxes["vga"], "VGA Subsystem\nframe buffer + timing\nvga.vhd", "#dde1ff", "#5968c5", box_font)
    draw_box(draw, boxes["display"], "VGA Monitor\nDisplayed frame", "#e8e8e8", "#7a7a7a", box_font)

    arrow(draw, (360, 245), (450, 215))
    arrow(draw, (360, 445), (450, 215))
    arrow(draw, (760, 215), (870, 215))
    arrow(draw, (760, 425), (870, 425))
    arrow(draw, (1050, 280), (1050, 360))
    arrow(draw, (1230, 430), (1290, 430))
    arrow(draw, (1410, 360), (1410, 290))

    draw.text((398, 176), "loads movie\nand sends commands", font=small_font, fill=(90, 90, 90))
    draw.text((790, 184), "control", font=small_font, fill=(90, 90, 90))
    draw.text((792, 392), "read MJPEG data", font=small_font, fill=(90, 90, 90))
    draw.text((1070, 308), "stream bytes", font=small_font, fill=(90, 90, 90))
    draw.text((1240, 405), "pixel stream", font=small_font, fill=(90, 90, 90))
    draw.text((1430, 320), "RGB + sync", font=small_font, fill=(90, 90, 90))

    img.save(OUTPUT_IMG)


def draw_digital_signal(draw, x0, y_mid, width, step_w, values, color, label, font):
    amp = 22
    draw.text((50, y_mid - 12), label, font=font, fill=(40, 40, 40))
    x = x0
    prev_y = y_mid + amp if values[0] == 0 else y_mid - amp
    draw.line((x, prev_y, x + step_w, prev_y), fill=color, width=4)
    x += step_w
    for v in values[1:]:
        y = y_mid + amp if v == 0 else y_mid - amp
        draw.line((x, prev_y, x, y), fill=color, width=4)
        draw.line((x, y, x + step_w, y), fill=color, width=4)
        prev_y = y
        x += step_w
    draw.line([(x0, y_mid), (x0 + width, y_mid)], fill=(220, 220, 220), width=1)


def make_timing_diagrams():
    title_font = get_font(28)
    label_font = get_font(20)
    small_font = get_font(17)

    # Diagram 1: control and bus activity
    img1 = Image.new("RGB", (1600, 900), (250, 248, 243))
    draw1 = ImageDraw.Draw(img1)
    draw1.text((60, 35), "Timing Diagram 1: Processor Control and OPB Read Activity", font=title_font, fill=(35, 35, 35))
    draw1.text((60, 75), "Illustrative sequence showing software control, bus grant, read transfer, and decoder consumption", font=small_font, fill=(95, 95, 95))

    x0 = 270
    step_w = 110
    steps = 10
    width = step_w * steps
    y_top = 170
    for i in range(steps + 1):
        x = x0 + i * step_w
        draw1.line((x, 130, x, 780), fill=(210, 210, 210), width=2 if i < steps else 1)
        if i < steps:
            draw1.text((x + 35, 135), f"T{i}", font=small_font, fill=(90, 90, 90))

    signals = [
        ("PPC write cmd", [0, 1, 0, 0, 0, 0, 0, 0, 0, 0], (175, 78, 58)),
        ("go", [0, 0, 1, 1, 1, 1, 1, 1, 1, 1], (190, 90, 50)),
        ("M_request", [0, 0, 0, 1, 1, 0, 1, 1, 0, 0], (79, 129, 189)),
        ("OPB_MGrant", [0, 0, 0, 0, 1, 0, 0, 1, 0, 0], (65, 105, 170)),
        ("M_select", [0, 0, 0, 0, 0, 1, 0, 0, 1, 0], (88, 155, 95)),
        ("OPB_xferAck", [0, 0, 0, 0, 0, 1, 0, 0, 1, 0], (70, 140, 80)),
        ("we / data valid", [0, 0, 0, 0, 0, 1, 0, 0, 1, 0], (142, 90, 180)),
        ("jpeg_ready", [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], (110, 110, 110)),
    ]
    for idx, (label, values, color) in enumerate(signals):
        y = y_top + idx * 72
        draw_digital_signal(draw1, x0, y, width, step_w, values, color, label, label_font)

    notes = [
        "T1: software writes command to 0x50000004",
        "T2: internal go flag becomes active",
        "T3-T4: custom peripheral requests OPB master access",
        "T5: bus grant and read transfer occur",
        "T5/T8: accepted transfer drives decoder input",
    ]
    ny = 785
    for note in notes:
        draw1.text((85, ny), f"- {note}", font=small_font, fill=(70, 70, 70))
        ny += 24
    img1.save(TIMING_IMG_1)

    # Diagram 2: stream/decode/display timing
    img2 = Image.new("RGB", (1600, 940), (245, 248, 251))
    draw2 = ImageDraw.Draw(img2)
    draw2.text((60, 35), "Timing Diagram 2: MJPEG Stream, Decode, and VGA Display Flow", font=title_font, fill=(35, 35, 35))
    draw2.text((60, 75), "Illustrative relation between DDR reads, JPEG markers, decoder output, frame end, and VGA refresh", font=small_font, fill=(95, 95, 95))

    x0 = 270
    step_w = 110
    steps = 10
    width = step_w * steps
    y_top = 170
    for i in range(steps + 1):
        x = x0 + i * step_w
        draw2.line((x, 130, x, 820), fill=(210, 210, 210), width=2 if i < steps else 1)
        if i < steps:
            draw2.text((x + 35, 135), f"T{i}", font=small_font, fill=(90, 90, 90))

    signals2 = [
        ("DDR read", [0, 0, 1, 1, 1, 1, 1, 0, 0, 0], (79, 129, 189)),
        ("SOI detect", [0, 0, 1, 0, 0, 0, 0, 0, 0, 0], (230, 145, 56)),
        ("jpeg_datavalid", [0, 0, 0, 1, 1, 1, 1, 0, 0, 0], (142, 90, 180)),
        ("RGB out valid", [0, 0, 0, 0, 1, 1, 1, 1, 0, 0], (80, 160, 105)),
        ("EOI detect", [0, 0, 0, 0, 0, 0, 1, 0, 0, 0], (201, 73, 83)),
        ("vga_ready", [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], (110, 110, 110)),
        ("frame repeat / loop", [0, 0, 0, 0, 0, 0, 0, 1, 1, 0], (45, 125, 150)),
    ]
    for idx, (label, values, color) in enumerate(signals2):
        y = y_top + idx * 78
        draw_digital_signal(draw2, x0, y, width, step_w, values, color, label, label_font)

    draw2.text((84, 760), "- SOI = Start Of Image marker (FFD8)", font=small_font, fill=(70, 70, 70))
    draw2.text((84, 786), "- EOI = End Of Image marker (FFD9)", font=small_font, fill=(70, 70, 70))
    draw2.text((84, 812), "- After EOI, the design can repeat a frame or advance depending on control state", font=small_font, fill=(70, 70, 70))
    draw2.text((84, 838), "- The README/script hack appends 'ENDE' to help detect stream end for looping", font=small_font, fill=(70, 70, 70))
    img2.save(TIMING_IMG_2)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.style = f"Heading {level}"
    p.add_run(text)


def add_bullet(doc, text):
    doc.add_paragraph(text, style="List Bullet")


def build_doc():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    doc.styles["Heading 1"].font.name = "Calibri"
    doc.styles["Heading 1"].font.size = Pt(18)
    doc.styles["Heading 1"].font.bold = True
    doc.styles["Heading 2"].font.name = "Calibri"
    doc.styles["Heading 2"].font.size = Pt(14)
    doc.styles["Heading 2"].font.bold = True

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("MJPEG Decoder FPGA Project Report")
    run.bold = True
    run.font.size = Pt(22)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("Detailed description, architecture diagram, file explanation, workflow, and limitations")

    doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(OUTPUT_IMG), width=Inches(6.9))

    doc.add_page_break()

    add_heading(doc, "1. Introduction", 1)
    doc.add_paragraph(
        "This project is an FPGA-based MJPEG decoder implemented for the Xilinx XUP Virtex-II Pro Development System. "
        "The design combines a PowerPC 405 processor, DDR memory, UART communication, a custom OPB peripheral, a hardware JPEG decoder pipeline, and a VGA controller. "
        "Its goal is to read MJPEG image or video data from memory, decode it in hardware, and display the decoded frames on a VGA monitor in real time."
    )
    doc.add_paragraph(
        "The project is an example of hardware/software co-design. The processor software is responsible for control and user interaction, while the actual decoding and display path is implemented in VHDL for acceleration."
    )

    add_heading(doc, "2. Objective", 1)
    doc.add_paragraph(
        "The objective of the project is to create a working MJPEG playback system on FPGA hardware. "
        "The system should accept MJPEG streams stored in DDR memory, decode JPEG frames using dedicated logic, and continuously send pixel data to a VGA display. "
        "It also demonstrates memory interfacing, bus communication, flow control, and video output generation on an embedded FPGA platform."
    )

    add_heading(doc, "3. Platform and Tools", 1)
    for item in [
        "Target board: Xilinx XUP Virtex-II Pro Development System Rev C",
        "FPGA family: Virtex-II Pro",
        "Processor: PPC405 at 100 MHz",
        "Memory: DDR SDRAM",
        "Peripherals: UART, LEDs, switches, push buttons, VGA output",
        "Development environment: Xilinx Embedded Development Kit (EDK) 8.2",
        "Source language: VHDL for hardware and C for embedded control software",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "4. High-Level Working Principle", 1)
    for item in [
        "A compatible MJPEG file is placed in DDR memory.",
        "The PPC405 software sends control commands to the custom peripheral through memory-mapped writes.",
        "The custom peripheral named myipif reads compressed data from DDR over the OPB bus.",
        "The JPEG hardware pipeline decodes the incoming byte stream stage by stage.",
        "The VGA subsystem stores or streams the decoded RGB pixel data and generates sync signals.",
        "The final image or frame sequence appears on the VGA monitor.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "5. Architecture Description", 1)
    doc.add_paragraph(
        "The complete architecture is centered around the custom peripheral `myipif`. "
        "This block is both a slave and a master on the OPB bus. As a slave, it accepts software commands from the processor. "
        "As a master, it reads MJPEG data from DDR memory. The read data is passed into the JPEG decoder pipeline, which outputs decoded pixel values, image size information, and flow-control signals. "
        "Those decoded values are then consumed by the VGA block, which generates timing and RGB outputs for the display."
    )
    doc.add_paragraph(
        "The project also includes support logic for LEDs, switches, and push buttons, although the main functional path is DDR memory -> myipif -> JPEG decoder -> VGA."
    )

    add_heading(doc, "6. Timing Diagram Explanation", 1)
    doc.add_paragraph(
        "The following timing diagrams are illustrative diagrams prepared from the observed control flow in the source files. "
        "They are intended for report explanation and viva discussion rather than as formal post-synthesis waveforms from a simulator."
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(TIMING_IMG_1), width=Inches(6.9))
    doc.add_paragraph(
        "Timing Diagram 1 explains how the PPC405 software writes a command, how the `go` state becomes active, and how `myipif` requests OPB bus access to fetch data from DDR memory. "
        "Once the bus grant and transfer acknowledge signals are active, the internal write-enable/data-valid path feeds the JPEG decoder pipeline."
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(TIMING_IMG_2), width=Inches(6.9))
    doc.add_paragraph(
        "Timing Diagram 2 shows the relationship between DDR reads, JPEG marker detection, decoder-valid output, RGB generation, and VGA frame handling. "
        "The design detects Start Of Image and End Of Image markers and can repeat or continue frames depending on the internal playback logic and control register settings."
    )

    add_heading(doc, "7. Project Folder Hierarchy", 1)
    doc.add_paragraph(
        "The archive is organized as an SVN-style hardware project. The main working copy is stored inside `mjpeg-decoder`, while a second top-level `tags/start` folder contains a snapshot copy of the same project tree. "
        "The hierarchy below reflects the actual structure found in the folder."
    )

    hierarchy_lines = [
        r"mjpeg-decoder_latest/",
        r"  mjpeg-decoder/",
        r"    branches/                      -> empty in this archive",
        r"    tags/                          -> empty in this archive",
        r"    trunk/                         -> main project source",
        r"      Readme.txt                   -> project summary and usage notes",
        r"      mjpeg.pdf                    -> project documentation PDF",
        r"      gpl-2.0.txt                  -> license file",
        r"      mjpeg/",
        r"        system.mhs                 -> hardware system description",
        r"        system.mss                 -> software system settings",
        r"        system.xmp                 -> Xilinx project metadata",
        r"        system.make                -> build targets",
        r"        system_incl.make           -> generated make includes",
        r"        __xps/                     -> Xilinx internal project options",
        r"        data/                      -> constraints and sample media",
        r"        etc/                       -> download and build helper files",
        r"        implementation/            -> generated implementation outputs",
        r"        coregen/                   -> generated Xilinx IP cores",
        r"        pcores/",
        r"          myipif/",
        r"            data/                 -> IP metadata files",
        r"            hdl/vhdl/             -> main custom VHDL source files",
        r"        TestApp_Peripheral/",
        r"          src/                    -> embedded C control program",
        r"      tools/                       -> encode/download helper scripts",
        r"    web_uploads/                   -> repository import/check-in scripts",
        r"  tags/",
        r"    start/                         -> duplicate tagged snapshot of the project",
    ]
    tree_para = doc.add_paragraph()
    tree_run = tree_para.add_run("\n".join(hierarchy_lines))
    tree_run.font.name = "Consolas"
    tree_run.font.size = Pt(9.5)

    add_heading(doc, "8. Folder-Wise Description", 1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Folder / File"
    hdr[1].text = "Level"
    hdr[2].text = "Description"
    for cell in hdr:
        set_cell_shading(cell, "D9EAF7")

    rows = [
        ("mjpeg-decoder/", "Root project repo", "Main SVN-style repository folder included in the archive."),
        ("mjpeg-decoder/branches/", "Repository branch area", "Present but empty in this copy."),
        ("mjpeg-decoder/tags/", "Repository tag area", "Present but empty in this copy."),
        ("mjpeg-decoder/trunk/", "Primary source tree", "Contains the real project source, documentation, and buildable Xilinx design."),
        ("mjpeg-decoder/trunk/Readme.txt", "Top-level file", "Explains synthesis flow, supported MJPEG container expectations, helper scripts, and license notes."),
        ("mjpeg-decoder/trunk/mjpeg.pdf", "Documentation", "Original project PDF documentation included with the source."),
        ("mjpeg-decoder/trunk/gpl-2.0.txt", "License", "GPL v2 license text."),
        ("mjpeg-decoder/trunk/mjpeg/", "EDK project", "Main Xilinx EDK hardware/software project directory."),
        ("mjpeg-decoder/trunk/mjpeg/system.mhs", "Hardware config", "Defines the processor, buses, memory controller, UART, and custom peripheral."),
        ("mjpeg-decoder/trunk/mjpeg/system.mss", "Software config", "Defines standalone OS settings and drivers."),
        ("mjpeg-decoder/trunk/mjpeg/system.xmp", "Project metadata", "Main Xilinx Platform Studio project file."),
        ("mjpeg-decoder/trunk/mjpeg/system.make", "Build file", "Generated makefile used to build and download the design."),
        ("mjpeg-decoder/trunk/mjpeg/system_incl.make", "Build include", "Generated helper make include file."),
        ("mjpeg-decoder/trunk/mjpeg/__xps/", "Tool metadata", "Stores XPS GUI and platform generation options."),
        ("mjpeg-decoder/trunk/mjpeg/data/", "Inputs and constraints", "Contains `system.ucf` plus sample media such as `lena.jpg` and `herkules.avi`."),
        ("mjpeg-decoder/trunk/mjpeg/etc/", "Board programming support", "Contains `download.cmd`, bitgen options, and runtime options."),
        ("mjpeg-decoder/trunk/mjpeg/implementation/", "Generated outputs", "Contains generated netlists and implementation-stage artifacts."),
        ("mjpeg-decoder/trunk/mjpeg/coregen/", "Generated Xilinx IP", "Contains FIFOs, memories, and arithmetic blocks created by CoreGen."),
        ("mjpeg-decoder/trunk/mjpeg/pcores/", "Custom IP cores", "Holds the user-defined peripheral source tree."),
        ("mjpeg-decoder/trunk/mjpeg/pcores/myipif/data/", "IP metadata", "Contains MPD and PAO files describing the custom peripheral."),
        ("mjpeg-decoder/trunk/mjpeg/pcores/myipif/hdl/vhdl/", "Custom VHDL", "Contains the MJPEG decoder, VGA logic, FIFOs, testbench, and top-level custom peripheral."),
        ("mjpeg-decoder/trunk/mjpeg/TestApp_Peripheral/src/", "Embedded software", "Contains the C control program and linker script."),
        ("mjpeg-decoder/trunk/tools/", "Helper scripts", "Contains `encode_mjpeg.sh`, `xmddownload`, and `usbdownload`."),
        ("mjpeg-decoder/web_uploads/", "Maintenance scripts", "Contains old repository import and check-in scripts, not the decoder datapath itself."),
        ("tags/start/", "Snapshot copy", "A second copy of the project tree provided as a tagged starting snapshot."),
    ]
    for row in rows:
        cells = table.add_row().cells
        cells[0].text = row[0]
        cells[1].text = row[1]
        cells[2].text = row[2]

    add_heading(doc, "9. Main Hardware Files and Their Roles", 1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "File / Folder"
    hdr[1].text = "Type"
    hdr[2].text = "Purpose"
    for cell in hdr:
        set_cell_shading(cell, "D9EAF7")

    rows = [
        ("mjpeg/system.mhs", "Hardware config", "Defines the board, processor, buses, UART, DDR, and custom myipif peripheral."),
        ("mjpeg/system.mss", "Software config", "Defines OS and drivers for the embedded software environment."),
        ("mjpeg/system.xmp", "Project metadata", "Main Xilinx Platform Studio project metadata and software project references."),
        ("mjpeg/system.make", "Build script", "Generated makefile used for netlist generation, bitstream creation, BRAM initialization, and board download."),
        ("mjpeg/data/system.ucf", "Constraints", "Maps FPGA pins for DDR, UART, VGA, switches, buttons, and LEDs."),
        ("mjpeg/pcores/myipif/hdl/vhdl/myipif.vhd", "Top-level VHDL", "Custom OPB peripheral that controls data flow between DDR, decoder, and VGA."),
        ("mjpeg/pcores/myipif/hdl/vhdl/jpeg.vhd", "Top-level decoder", "Builds the complete JPEG decoding pipeline."),
        ("mjpeg/pcores/myipif/hdl/vhdl/jpeg_header.vhd", "Decoder stage", "Parses JPEG headers and extracts coding parameters."),
        ("mjpeg/pcores/myipif/hdl/vhdl/jpeg_huffman.vhd", "Decoder stage", "Performs Huffman decoding on compressed data."),
        ("mjpeg/pcores/myipif/hdl/vhdl/jpeg_dequantize.vhd", "Decoder stage", "Applies dequantization to coefficient data."),
        ("mjpeg/pcores/myipif/hdl/vhdl/jpeg_idct.vhd", "Decoder stage", "Performs inverse discrete cosine transform."),
        ("mjpeg/pcores/myipif/hdl/vhdl/jpeg_upsampling.vhd", "Decoder stage", "Upsamples chroma data for color reconstruction."),
        ("mjpeg/pcores/myipif/hdl/vhdl/jpeg_YCbCr2RGB.vhd", "Decoder stage", "Converts decoded color values to RGB."),
        ("mjpeg/pcores/myipif/hdl/vhdl/vga.vhd", "Display logic", "Handles VGA display control and frame output."),
        ("mjpeg/pcores/myipif/hdl/vhdl/vga_memory.vhd", "Display memory", "Stores pixel data used by the VGA path."),
        ("mjpeg/pcores/myipif/hdl/vhdl/vga_signals.vhd", "Timing logic", "Generates VGA timing and synchronization signals."),
        ("mjpeg/TestApp_Peripheral/src/TestApp_Peripheral.c", "Embedded software", "Simple console software used to control playback and decoder behavior."),
        ("mjpeg/coregen/", "Generated IP", "Contains Xilinx CoreGen-generated memory, FIFO, and arithmetic building blocks."),
        ("mjpeg/implementation/", "Implementation outputs", "Contains generated implementation netlists and supporting synthesized artifacts."),
        ("tools/encode_mjpeg.sh", "Helper script", "Converts videos to MJPEG AVI and appends the ENDE marker hack used by this design."),
        ("tools/xmddownload", "Helper script", "Downloads image or video data to memory through XMD."),
        ("tools/usbdownload", "Helper script", "Programs the FPGA via JTAG using iMPACT."),
    ]
    for row in rows:
        cells = table.add_row().cells
        cells[0].text = row[0]
        cells[1].text = row[1]
        cells[2].text = row[2]

    add_heading(doc, "10. Decoder Pipeline Description", 1)
    for item in [
        "Input buffering: compressed JPEG bytes are buffered using FIFOs.",
        "Marker handling: special JPEG marker bytes are detected and filtered.",
        "Header parsing: frame size, quantization tables, and Huffman table information are extracted.",
        "Huffman decoding: variable-length encoded coefficients are decoded.",
        "Dequantization: quantized coefficients are scaled using JPEG quantization tables.",
        "De-zigzag and IDCT: coefficient blocks are reordered and transformed back to spatial domain values.",
        "Upsampling: chroma components are expanded when subsampling is used.",
        "Color conversion: YCbCr values are converted into RGB pixel data.",
        "Display output: RGB pixels are sent to the VGA system for rendering.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "11. Software Control", 1)
    doc.add_paragraph(
        "The software application `TestApp_Peripheral.c` runs on the PPC405 processor and writes command values to the memory-mapped control register at address 0x50000004. "
        "Through this interface the user can start decoding, stop it, enable or disable burst mode, reset the hardware, pause playback, show the next frame, and change playback speed."
    )
    for item in [
        "1 = Go / start playback",
        "2 = Stop / release bus",
        "3 = Burst mode on",
        "4 = Burst mode off",
        "5 = Reset",
        "14 = Pause on",
        "15 = Pause off",
        "16 = Next frame",
        "17 = Faster",
        "18 = Slower",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "12. Input Format and Data Handling", 1)
    doc.add_paragraph(
        "The README explains that common AVI containers containing only an MJPEG video stream can be used. "
        "For looped playback, the project expects the string `ENDE ENDE ENDE ...` to be appended at the end of the file. "
        "This is explicitly described in the source as a quick proof-of-concept hack. When the hardware sees the ASCII word `ENDE`, it uses it as an end-of-stream marker and resets the read address handling."
    )

    add_heading(doc, "13. Build and Deployment Flow", 1)
    for item in [
        "Open the EDK project from the `mjpeg` folder.",
        "Use `system.make` or Xilinx Platform Studio to generate the netlist and bitstream.",
        "Run the `init_bram` target if BRAM initialization with software is required.",
        "Program the FPGA board using iMPACT through `etc/download.cmd` or `tools/usbdownload`.",
        "Load a compatible MJPEG file into DDR memory using `tools/xmddownload`.",
        "Run the embedded software application and send playback commands over UART.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "14. Edits Made In This Report", 1)
    for item in [
        "Added a full architecture block diagram for the project.",
        "Reorganized the report according to the real folder hierarchy found in the archive.",
        "Added a dedicated folder-wise explanation section.",
        "Added timing diagrams for processor control, bus reads, decoder data flow, and VGA output behavior.",
        "Added a more complete explanation of the custom peripheral, decoder pipeline, and software control path.",
        "Preserved the original project summary while expanding it into a formal report format suitable for a Word document.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "15. Strengths of the Project", 1)
    for item in [
        "Demonstrates complete hardware/software co-design.",
        "Implements a real JPEG decoder pipeline in VHDL.",
        "Integrates memory access, bus control, and VGA output.",
        "Useful as a learning project for FPGA multimedia processing.",
        "Shows how an embedded processor can supervise dedicated accelerator logic.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "16. Limitations and Observations", 1)
    for item in [
        "The project is tied to an old Xilinx EDK 8.2 flow and legacy Virtex-II Pro hardware.",
        "The archive appears incomplete in places. `system.xmp` references `TestApp_Memory`, but that folder is not present.",
        "The expected generated bitstream file `implementation/download.bit` is not included.",
        "The looped playback mechanism relies on the `ENDE` text marker instead of a robust container parser.",
        "Some folders contain generated artifacts that depend on old Xilinx tool versions and may be hard to rebuild on a modern machine.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "17. Conclusion", 1)
    doc.add_paragraph(
        "This project is a complete FPGA-based MJPEG playback system that combines a PowerPC processor, DDR memory, custom VHDL decoder logic, and VGA output. "
        "It is a valuable educational and demonstration design for understanding JPEG decoding, bus interfacing, flow control, and real-time video display on FPGA hardware. "
        "Although it depends on legacy tools and contains some proof-of-concept shortcuts, it clearly shows the structure of a practical embedded multimedia accelerator."
    )

    add_heading(doc, "18. Project Explanation In Simple Words", 1)
    doc.add_paragraph(
        "In simple terms, this project is a hardware video player built on an FPGA board. A compressed MJPEG video or image is first stored in memory. "
        "A processor then tells the hardware when to start. The custom hardware block fetches the compressed JPEG data from memory, decodes it step by step, converts it into RGB pixel values, and sends those values to the VGA monitor. "
        "This makes the project a good example of how software can control hardware acceleration in an embedded system."
    )
    doc.add_paragraph(
        "The most important idea in the project is the separation of work. The processor does the control work, such as start, stop, pause, and speed change commands. "
        "The heavy image-processing work is done by dedicated VHDL modules. Because the decoding is implemented in hardware, the design demonstrates how multimedia tasks can be accelerated efficiently on FPGA platforms."
    )

    add_heading(doc, "19. Suggested Short Description for Viva or Presentation", 1)
    doc.add_paragraph(
        "This project implements an MJPEG decoder on a Xilinx Virtex-II Pro FPGA using Xilinx EDK. "
        "Compressed MJPEG data is stored in DDR memory, read by a custom peripheral, decoded by a hardware JPEG pipeline, and displayed through VGA. "
        "A PPC405 processor controls playback using memory-mapped commands. The project demonstrates hardware/software co-design, video processing, memory interfacing, and real-time display generation."
    )

    new_section = doc.add_section(WD_SECTION.NEW_PAGE)
    footer = new_section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer)

    doc.save(OUTPUT_DOC)


if __name__ == "__main__":
    make_diagram()
    make_timing_diagrams()
    build_doc()
