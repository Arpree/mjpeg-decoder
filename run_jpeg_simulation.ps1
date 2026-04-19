$ErrorActionPreference = "Stop"

$root = "C:\Users\ArPre\Downloads\mjpeg-decoder_latest"
$pythonExe = "C:\Users\ArPre\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$fuseExe = "C:\Xilinx\bin\nt\fuse.exe"
$workDir = Join-Path $root "sim_work"
$isimLib = Join-Path $root "isim_local\XilinxCoreLib"
$prjFile = Join-Path $root "simulate_jpeg_decoder_isim.prj"
$isimExe = Join-Path $root "jpeg_testbench_isim.exe"
$isimTcl = Join-Path $root "isim_run.tcl"
$jpegFile = Join-Path $root "mjpeg-decoder\trunk\mjpeg\data\lena.jpg"
$logFile = Join-Path $workDir "lena_rgb.log"
$previewPng = Join-Path $workDir "lena_decoded_preview.png"
$compileLog = Join-Path $workDir "fuse_compile.log"
$runLog = Join-Path $workDir "isim_run.log"

if (-not (Test-Path $fuseExe)) { throw "Xilinx fuse.exe not found at $fuseExe" }
if (-not (Test-Path $prjFile)) { throw "Project file not found: $prjFile" }
if (-not (Test-Path $jpegFile)) { throw "JPEG input file not found: $jpegFile" }
if (-not (Test-Path $isimTcl)) { throw "ISim TCL file not found: $isimTcl" }

New-Item -ItemType Directory -Force -Path $workDir | Out-Null
New-Item -ItemType Directory -Force -Path $isimLib | Out-Null

Remove-Item -LiteralPath $compileLog -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $runLog -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $logFile -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $previewPng -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $isimExe -Force -ErrorAction SilentlyContinue

Write-Host "Step 1/3: compiling simulation executable..."
& $fuseExe -intstyle ise -incremental "-lib" "XilinxCoreLib=$isimLib" -prj $prjFile -top jpeg_testbench -o $isimExe 2>&1 | Tee-Object -FilePath $compileLog
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $isimExe)) {
    Write-Host ""
    Write-Host "Compilation did not complete."
    Write-Host "See the compile log here:"
    Write-Host "  $compileLog"
    exit 1
}

Write-Host ""
Write-Host "Step 2/3: running simulation..."
Push-Location $workDir
try {
    & $isimExe "-tclbatch" $isimTcl "-generic_top" "jpeg_file_name=$jpegFile" "-generic_top" "log_file_name=$logFile" 2>&1 | Tee-Object -FilePath $runLog
}
finally {
    Pop-Location
}

Write-Host ""
if (Test-Path $logFile) {
    Write-Host "Step 3/3: creating preview image..."
    & $pythonExe (Join-Path $root "rgb_log_to_png.py") $logFile $jpegFile $previewPng 1000000 2>&1 | Tee-Object -FilePath $runLog -Append
}

Write-Host ""
Write-Host "Done."
Write-Host "Compile log : $compileLog"
Write-Host "Run log     : $runLog"
if (Test-Path $logFile) {
    Write-Host "RGB log     : $logFile"
}
if (Test-Path $previewPng) {
    Write-Host "Preview PNG : $previewPng"
}
