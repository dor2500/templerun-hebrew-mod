using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Reflection;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace TempleRun3DPC;

static class Program
{
    [STAThread]
    static void Main()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0);
        listener.Start();
        int port = ((IPEndPoint)listener.LocalEndpoint).Port;
        string url = $"http://127.0.0.1:{port}/index.html";

        Task.Run(async () =>
        {
            var asm = Assembly.GetExecutingAssembly();
            while (true)
            {
                var client = await listener.AcceptTcpClientAsync();
                _ = Task.Run(async () =>
                {
                    using (client)
                    using (var stream = client.GetStream())
                    {
                        var buf = new byte[2048];
                        int n = await stream.ReadAsync(buf, 0, buf.Length);
                        string req = Encoding.UTF8.GetString(buf, 0, n);
                        string path = "index.html";
                        var parts = req.Split(' ');
                        if (parts.Length > 1) path = parts[1].TrimStart('/');
                        if (string.IsNullOrEmpty(path)) path = "index.html";

                        using var res = asm.GetManifestResourceStream("www." + path);
                        if (res == null)
                        {
                            byte[] nf = Encoding.ASCII.GetBytes("HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n");
                            await stream.WriteAsync(nf);
                            return;
                        }
                        using var ms = new MemoryStream();
                        await res.CopyToAsync(ms);
                        byte[] body = ms.ToArray();
                        string mime = path.EndsWith(".js") ? "application/javascript"
                                    : path.EndsWith(".css") ? "text/css"
                                    : path.EndsWith(".png") ? "image/png"
                                    : "text/html; charset=utf-8";
                        byte[] hdr = Encoding.ASCII.GetBytes($"HTTP/1.1 200 OK\r\nContent-Type: {mime}\r\nContent-Length: {body.Length}\r\nConnection: close\r\n\r\n");
                        await stream.WriteAsync(hdr);
                        await stream.WriteAsync(body);
                    }
                });
            }
        });

        try
        {
            string edge = @"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe";
            if (File.Exists(edge))
                Process.Start(new ProcessStartInfo(edge, $"--app={url} --window-size=480,860"));
            else
                Process.Start(new ProcessStartInfo(url) { UseShellExecute = true });
        }
        catch { Process.Start(new ProcessStartInfo(url) { UseShellExecute = true }); }

        MessageBox.Show("טמבל רץ 3D פועל בחלון המשחק!\nלחץ אישור כשתסיים לשחק כדי לסגור את השרת.", "טמבל רץ 3D", MessageBoxButtons.OK, MessageBoxIcon.Information);
    }
}
