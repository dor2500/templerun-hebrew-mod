# Temple Run Hebrew mod - small Windows window for updating the patcher and building/installing the mod.
# Run with TempleRunHebrew.cmd (or: powershell -ExecutionPolicy Bypass -File TempleRunHebrew.ps1)
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Repo = 'dor2500/templerun-hebrew-mod'
$Root = $PSScriptRoot
$VersionFile = Join-Path $Root 'VERSION'
$SettingsFile = Join-Path $Root 'work\gui.json'

function Get-LocalVersion { if (Test-Path $VersionFile) { (Get-Content $VersionFile -Raw).Trim() } else { '0.0.0' } }
function Compare-Version($a, $b) { [version]($a.TrimStart('v')) -lt [version]($b.TrimStart('v')) }

$form = New-Object Windows.Forms.Form
$form.Text = 'טמפל ראן בעברית'
$form.RightToLeft = 'Yes'
$form.RightToLeftLayout = $true
$form.Size = New-Object Drawing.Size(560, 430)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.Font = New-Object Drawing.Font('Segoe UI', 10)

$title = New-Object Windows.Forms.Label
$title.Text = 'מוד עברית ל-Temple Run'
$title.Font = New-Object Drawing.Font('Segoe UI', 15, [Drawing.FontStyle]::Bold)
$title.AutoSize = $true
$title.Location = New-Object Drawing.Point(20, 15)
$form.Controls.Add($title)

$ver = New-Object Windows.Forms.Label
$ver.AutoSize = $true
$ver.Location = New-Object Drawing.Point(22, 55)
$ver.Text = "גרסה מותקנת: $(Get-LocalVersion)"
$form.Controls.Add($ver)

$btnUpdate = New-Object Windows.Forms.Button
$btnUpdate.Text = 'בדוק עדכונים'
$btnUpdate.Size = New-Object Drawing.Size(160, 36)
$btnUpdate.Location = New-Object Drawing.Point(20, 85)
$form.Controls.Add($btnUpdate)

$lblApkm = New-Object Windows.Forms.Label
$lblApkm.Text = 'קובץ המשחק שלך (.apkm):'
$lblApkm.AutoSize = $true
$lblApkm.Location = New-Object Drawing.Point(22, 140)
$form.Controls.Add($lblApkm)

$txtApkm = New-Object Windows.Forms.TextBox
$txtApkm.Size = New-Object Drawing.Size(400, 26)
$txtApkm.Location = New-Object Drawing.Point(20, 165)
$txtApkm.RightToLeft = 'No'
$form.Controls.Add($txtApkm)

$btnBrowse = New-Object Windows.Forms.Button
$btnBrowse.Text = 'בחר...'
$btnBrowse.Size = New-Object Drawing.Size(90, 28)
$btnBrowse.Location = New-Object Drawing.Point(430, 164)
$form.Controls.Add($btnBrowse)

$lblTheme = New-Object Windows.Forms.Label
$lblTheme.Text = 'עולם:'
$lblTheme.AutoSize = $true
$lblTheme.Location = New-Object Drawing.Point(240, 214)
$form.Controls.Add($lblTheme)

$cmbTheme = New-Object Windows.Forms.ComboBox
$cmbTheme.DropDownStyle = 'DropDownList'
$cmbTheme.Size = New-Object Drawing.Size(150, 28)
$cmbTheme.Location = New-Object Drawing.Point(300, 210)
$Themes = [ordered]@{ 'מקדש זהב' = 'golden'; 'מקדש קרח' = 'ice'; 'הר געש (לבה)' = 'lava'; 'מדבר' = 'desert'; 'ממתקים' = 'candy'; 'ניאון לילה' = 'neon'; 'רעלים' = 'toxic' }
foreach ($k in $Themes.Keys) { [void]$cmbTheme.Items.Add($k) }
$cmbTheme.SelectedIndex = 0
$form.Controls.Add($cmbTheme)

$btnBuild = New-Object Windows.Forms.Button
$btnBuild.Text = 'בנה והתקן בטלפון'
$btnBuild.Size = New-Object Drawing.Size(200, 40)
$btnBuild.Location = New-Object Drawing.Point(20, 205)
$btnBuild.Font = New-Object Drawing.Font('Segoe UI', 11, [Drawing.FontStyle]::Bold)
$form.Controls.Add($btnBuild)

$log = New-Object Windows.Forms.TextBox
$log.Multiline = $true
$log.ScrollBars = 'Vertical'
$log.ReadOnly = $true
$log.RightToLeft = 'No'
$log.Font = New-Object Drawing.Font('Consolas', 9)
$log.Size = New-Object Drawing.Size(500, 120)
$log.Location = New-Object Drawing.Point(20, 255)
$form.Controls.Add($log)

function Write-Log($s) { $log.AppendText("$s`r`n"); [Windows.Forms.Application]::DoEvents() }

if (Test-Path $SettingsFile) {
    $saved = Get-Content $SettingsFile -Raw | ConvertFrom-Json
    $txtApkm.Text = $saved.apkm
    $i = @($Themes.Values).IndexOf([string]$saved.theme)
    if ($i -ge 0) { $cmbTheme.SelectedIndex = $i }
}

$btnBrowse.Add_Click({
    $dlg = New-Object Windows.Forms.OpenFileDialog
    $dlg.Filter = 'Temple Run (*.apkm)|*.apkm'
    if ($dlg.ShowDialog() -eq 'OK') { $txtApkm.Text = $dlg.FileName }
})

$btnUpdate.Add_Click({
    try {
        Write-Log 'Checking GitHub releases...'
        $rel = Invoke-RestMethod "https://api.github.com/repos/$Repo/releases/latest" -Headers @{ 'User-Agent' = 'templerun-hebrew-mod' }
        $local = Get-LocalVersion
        if (-not (Compare-Version $local $rel.tag_name)) {
            Write-Log "Up to date ($local)."
            [Windows.Forms.MessageBox]::Show('יש לך את הגרסה האחרונה.', 'עדכון') | Out-Null
            return
        }
        $ans = [Windows.Forms.MessageBox]::Show("גרסה חדשה $($rel.tag_name) זמינה. לעדכן?", 'עדכון', 'YesNo')
        if ($ans -ne 'Yes') { return }
        $tmp = Join-Path $env:TEMP ('trhe_' + [guid]::NewGuid())
        New-Item -ItemType Directory $tmp | Out-Null
        $zip = Join-Path $tmp 'src.zip'
        Write-Log "Downloading $($rel.tag_name)..."
        Invoke-WebRequest $rel.zipball_url -OutFile $zip -Headers @{ 'User-Agent' = 'templerun-hebrew-mod' }
        Expand-Archive $zip -DestinationPath $tmp
        $src = Get-ChildItem $tmp -Directory | Select-Object -First 1
        Get-ChildItem $src.FullName | Where-Object { $_.Name -ne 'work' } |
            ForEach-Object { Copy-Item $_.FullName -Destination $Root -Recurse -Force }
        Remove-Item $tmp -Recurse -Force
        $ver.Text = "גרסה מותקנת: $(Get-LocalVersion)"
        Write-Log "Updated to $($rel.tag_name). Press build to apply it to the game."
        [Windows.Forms.MessageBox]::Show('העדכון הותקן. לחץ "בנה והתקן בטלפון" כדי להחיל אותו על המשחק. (כדי לראות שינויים בחלון עצמו פתח אותו מחדש.)', 'עדכון') | Out-Null
    } catch { Write-Log "Update failed: $_" }
})

$btnBuild.Add_Click({
    $apkm = $txtApkm.Text
    if (-not (Test-Path $apkm)) { [Windows.Forms.MessageBox]::Show('בחר קודם את קובץ ה-.apkm של המשחק.') | Out-Null; return }
    New-Item -ItemType Directory (Join-Path $Root 'work') -Force | Out-Null
    $theme = $Themes[$cmbTheme.SelectedItem]
    @{ apkm = $apkm; theme = $theme } | ConvertTo-Json | Set-Content $SettingsFile
    $btnBuild.Enabled = $false; $btnUpdate.Enabled = $false
    try {
        Write-Log "Building, world: $theme (a few minutes)..." 
        $psi = New-Object Diagnostics.ProcessStartInfo 'python', "-u `"$(Join-Path $Root 'build.py')`" `"$apkm`" --install --theme $theme"
        $psi.WorkingDirectory = $Root
        $psi.UseShellExecute = $false
        $psi.RedirectStandardOutput = $true
        $psi.RedirectStandardError = $true
        $psi.CreateNoWindow = $true
        $p = [Diagnostics.Process]::Start($psi)
        while (-not $p.StandardOutput.EndOfStream) {
            $line = $p.StandardOutput.ReadLine()
            if ($line -and $line -notmatch 'Warning') { Write-Log $line }
        }
        $err = $p.StandardError.ReadToEnd()
        $p.WaitForExit()
        if ($p.ExitCode -eq 0) {
            Write-Log 'Done. In the game: Settings -> Language -> Russkiy.'
            [Windows.Forms.MessageBox]::Show('הותקן! במשחק: הגדרות ← שפה ← Русский', 'סיום') | Out-Null
        } else {
            Write-Log $err
            Write-Log "Build failed (exit $($p.ExitCode))."
        }
    } catch { Write-Log "Build failed: $_" }
    finally { $btnBuild.Enabled = $true; $btnUpdate.Enabled = $true }
})

[void]$form.ShowDialog()
