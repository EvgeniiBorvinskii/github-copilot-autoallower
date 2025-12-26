# VS Code Allow & Continue Button Detector - System Tray Launcher
# Runs in silent mode without showing command window

$pythonwPath = "C:\Users\KeyWest\AppData\Local\Programs\Python\Python313\pythonw.exe"
$scriptPath = Join-Path -Path $PSScriptRoot -ChildPath "allow_detector_tray.py"

if (Test-Path $pythonwPath) {
    Start-Process -FilePath $pythonwPath -ArgumentList $scriptPath -WindowStyle Hidden
} else {
    # Fallback: try to find pythonw in PATH
    $pythonw = Get-Command pythonw.exe -ErrorAction SilentlyContinue
    if ($pythonw) {
        Start-Process -FilePath $pythonw.Source -ArgumentList $scriptPath -WindowStyle Hidden
    } else {
        [System.Windows.Forms.MessageBox]::Show("Python not found. Please install Python 3.8 or higher.", "Error", [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Error)
    }
}
