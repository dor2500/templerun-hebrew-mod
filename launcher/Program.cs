using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net.Http;
using System.Text.Json;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace TempleRunLauncher;

static class Program
{
    private const string CurrentVersion = "2.1.0";
    private const string ApkUrl = "https://github.com/dor2500/templerun-hebrew-mod/releases/latest/download/TempleRun-Hebrew-Mod.apk";
    private const string ApiUrl = "https://api.github.com/repos/dor2500/templerun-hebrew-mod/releases/latest";

    [STAThread]
    static void Main()
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new LauncherForm());
    }

    private sealed class LauncherForm : Form
    {
        private readonly TextBox _log;
        private readonly Button _btnPlay;
        private readonly Button _btnUpdate;
        private readonly Button _btnReleases;

        public LauncherForm()
        {
            Text = "טמבל רץ — משגר למחשב ולאנדרואיד";
            RightToLeft = RightToLeft.Yes;
            RightToLeftLayout = true;
            Size = new Size(560, 420);
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            BackColor = Color.FromArgb(24, 22, 18);
            ForeColor = Color.FromArgb(245, 225, 170);
            Font = new Font("Segoe UI", 10f);

            var title = new Label
            {
                Text = "טמבל רץ — גרסה " + CurrentVersion,
                Font = new Font("Segoe UI", 16f, FontStyle.Bold),
                ForeColor = Color.FromArgb(255, 195, 65),
                AutoSize = true,
                Location = new Point(22, 18)
            };
            Controls.Add(title);

            var sub = new Label
            {
                Text = "משחק אוטומטי · כישופים רמה 5 · כסף ללא הגבלה · ללא פרסומות · דמויות Subway Surfers",
                ForeColor = Color.FromArgb(200, 185, 145),
                AutoSize = true,
                Location = new Point(22, 54)
            };
            Controls.Add(sub);

            _btnPlay = new Button
            {
                Text = "הורד, התקן והפעל משחק (ADB / אמולטור)",
                Size = new Size(500, 46),
                Location = new Point(22, 92),
                BackColor = Color.FromArgb(215, 135, 25),
                ForeColor = Color.Black,
                FlatStyle = FlatStyle.Flat,
                Font = new Font("Segoe UI", 11.5f, FontStyle.Bold)
            };
            _btnPlay.Click += async (_, _) => await InstallAndLaunchAsync();
            Controls.Add(_btnPlay);

            _btnUpdate = new Button
            {
                Text = "בדוק עדכונים ב-GitHub",
                Size = new Size(242, 38),
                Location = new Point(22, 150),
                BackColor = Color.FromArgb(48, 44, 36),
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat
            };
            _btnUpdate.Click += async (_, _) => await CheckUpdateAsync();
            Controls.Add(_btnUpdate);

            _btnReleases = new Button
            {
                Text = "פתח דף Releases",
                Size = new Size(242, 38),
                Location = new Point(280, 150),
                BackColor = Color.FromArgb(48, 44, 36),
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat
            };
            _btnReleases.Click += (_, _) => Process.Start(new ProcessStartInfo
            {
                FileName = "https://github.com/dor2500/templerun-hebrew-mod/releases",
                UseShellExecute = true
            });
            Controls.Add(_btnReleases);

            _log = new TextBox
            {
                Multiline = true,
                ReadOnly = true,
                RightToLeft = RightToLeft.No,
                ScrollBars = ScrollBars.Vertical,
                BackColor = Color.FromArgb(14, 13, 11),
                ForeColor = Color.FromArgb(210, 225, 200),
                Font = new Font("Consolas", 9f),
                Size = new Size(500, 162),
                Location = new Point(22, 202)
            };
            Controls.Add(_log);
            Log($"Ready (v{CurrentVersion}). Connect Android phone via USB or start Android Emulator.");
        }

        private void Log(string msg) => _log.AppendText(msg + Environment.NewLine);

        private static string? FindSdkTool(string rel)
        {
            string?[] roots =
            {
                Environment.GetEnvironmentVariable("ANDROID_HOME"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Android", "Sdk"),
                @"C:\Android\Sdk"
            };
            foreach (var r in roots)
            {
                if (string.IsNullOrWhiteSpace(r)) continue;
                var p = Path.Combine(r, rel);
                if (File.Exists(p)) return p;
            }
            return null;
        }

        private async Task InstallAndLaunchAsync()
        {
            _btnPlay.Enabled = false;
            try
            {
                var adb = FindSdkTool(Path.Combine("platform-tools", "adb.exe"));
                if (adb is null)
                {
                    Log("adb.exe not found. Please install Android SDK Platform-Tools.");
                    return;
                }

                var localApk = Path.Combine(AppContext.BaseDirectory, "TempleRun-Hebrew-Mod.apk");
                if (!File.Exists(localApk))
                {
                    var dlDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Downloads", "TempleRun-Hebrew-Mod");
                    Directory.CreateDirectory(dlDir);
                    localApk = Path.Combine(dlDir, "TempleRun-Hebrew-Mod.apk");
                }

                if (!File.Exists(localApk))
                {
                    Log("Downloading latest TempleRun-Hebrew-Mod.apk from GitHub...");
                    using var http = new HttpClient();
                    http.DefaultRequestHeaders.UserAgent.ParseAdd("TempleRunHebrewLauncher");
                    var bytes = await http.GetByteArrayAsync(ApkUrl);
                    await File.WriteAllBytesAsync(localApk, bytes);
                    Log($"Downloaded {bytes.Length / (1024 * 1024)} MB -> {localApk}");
                }
                else
                {
                    Log($"Using local APK: {localApk}");
                }

                var devices = await RunCmdAsync(adb, "devices");
                Log(devices.Trim());
                if (!devices.Contains("\tdevice"))
                {
                    var emu = FindSdkTool(Path.Combine("emulator", "emulator.exe"));
                    if (emu is not null)
                    {
                        var avds = (await RunCmdAsync(emu, "-list-avds")).Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries);
                        if (avds.Length > 0)
                        {
                            Log($"Starting Android Emulator ({avds[0]})...");
                            Process.Start(new ProcessStartInfo(emu, $"-avd {avds[0]}") { UseShellExecute = false });
                            await RunCmdAsync(adb, "wait-for-device");
                        }
                    }
                }

                Log("Installing APK...");
                Log(await RunCmdAsync(adb, $"install -r \"{localApk}\""));
                Log("Launching Temple Run Hebrew Mod...");
                Log(await RunCmdAsync(adb, "shell monkey -p com.imangi.templerun 1"));
            }
            catch (Exception ex)
            {
                Log("Error: " + ex.Message);
            }
            finally
            {
                _btnPlay.Enabled = true;
            }
        }

        private async Task CheckUpdateAsync()
        {
            _btnUpdate.Enabled = false;
            try
            {
                using var http = new HttpClient();
                http.DefaultRequestHeaders.UserAgent.ParseAdd("TempleRunHebrewLauncher");
                var json = await http.GetStringAsync(ApiUrl);
                using var doc = JsonDocument.Parse(json);
                var tag = doc.RootElement.GetProperty("tag_name").GetString() ?? "";
                Log($"Latest GitHub release: {tag} (installed: v{CurrentVersion})");
                if (Version.TryParse(tag.TrimStart('v'), out var rem) && Version.TryParse(CurrentVersion, out var cur) && rem > cur)
                {
                    var dlDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Downloads", "TempleRun-Hebrew-Mod");
                    Directory.CreateDirectory(dlDir);
                    var dst = Path.Combine(dlDir, "TempleRun-Hebrew-Mod.apk");
                    Log($"Downloading update {tag}...");
                    var bytes = await http.GetByteArrayAsync(ApkUrl);
                    await File.WriteAllBytesAsync(dst, bytes);
                    Log($"Update saved to {dst}. Click the big button to install!");
                }
                else
                {
                    Log("You already have the latest version.");
                }
            }
            catch (Exception ex)
            {
                Log("Update check failed: " + ex.Message);
            }
            finally
            {
                _btnUpdate.Enabled = true;
            }
        }

        private static async Task<string> RunCmdAsync(string exe, string args)
        {
            var psi = new ProcessStartInfo(exe, args)
            {
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false,
                CreateNoWindow = true
            };
            using var p = Process.Start(psi)!;
            var outTask = p.StandardOutput.ReadToEndAsync();
            var errTask = p.StandardError.ReadToEndAsync();
            await p.WaitForExitAsync();
            return (await outTask) + (await errTask);
        }
    }
}
