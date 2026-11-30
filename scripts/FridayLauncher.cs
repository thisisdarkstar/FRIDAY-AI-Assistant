using System;
using System.Diagnostics;
using System.IO;
using System.Net.Sockets;
using System.Windows.Forms;

namespace FridayLauncher
{
    internal static class Program
    {
        [STAThread]
        private static void Main(string[] args)
        {
            string rootDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            string mainPy = Path.Combine(rootDir, "main.py");

            if (!File.Exists(mainPy))
            {
                MessageBox.Show(
                    "Could not find main.py in:\n" + rootDir,
                    "FRIDAY AI Assistant",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error
                );
                return;
            }

            if (IsServerAlreadyRunning("127.0.0.1", 9999))
            {
                string electronExe = Path.Combine(rootDir, "apps", "desktop-ui", "node_modules", "electron", "dist", "electron.exe");
                string mainCjs = Path.Combine(rootDir, "apps", "desktop-ui", "electron", "main.cjs");
                if (Process.GetProcessesByName("electron").Length == 0 && File.Exists(electronExe) && File.Exists(mainCjs))
                {
                    var uiPsi = new ProcessStartInfo
                    {
                        FileName = electronExe,
                        Arguments = "\"" + mainCjs + "\"",
                        WorkingDirectory = Path.Combine(rootDir, "apps", "desktop-ui"),
                        UseShellExecute = false,
                        CreateNoWindow = true
                    };
                    uiPsi.EnvironmentVariables["FRIDAY_URL"] = "http://127.0.0.1:9999";
                    Process.Start(uiPsi);
                    return;
                }

                MessageBox.Show(
                    "FRIDAY is already running.\nUse the system tray icon or press Ctrl+Shift+Space (voice) / Ctrl+Shift+F (popup).",
                    "FRIDAY AI Assistant",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Information
                );
                return;
            }

            string pythonExe = Path.Combine(rootDir, "venv", "Scripts", "pythonw.exe");
            if (!File.Exists(pythonExe))
            {
                pythonExe = Path.Combine(rootDir, "venv", "Scripts", "python.exe");
            }
            if (!File.Exists(pythonExe))
            {
                pythonExe = "pythonw.exe";
            }

            string extraArgs = args != null && args.Length > 0 ? " " + string.Join(" ", args) : "";
            var psi = new ProcessStartInfo
            {
                FileName = pythonExe,
                Arguments = "\"" + mainPy + "\"" + extraArgs,
                WorkingDirectory = rootDir,
                UseShellExecute = false,
                CreateNoWindow = true,
                WindowStyle = ProcessWindowStyle.Hidden
            };

            try
            {
                Process.Start(psi);
            }
            catch (Exception ex)
            {
                MessageBox.Show(
                    "Failed to start FRIDAY:\n" + ex.Message,
                    "FRIDAY AI Assistant",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error
                );
            }
        }

        private static bool IsServerAlreadyRunning(string host, int port)
        {
            try
            {
                using (var client = new TcpClient())
                {
                    var result = client.BeginConnect(host, port, null, null);
                    bool connected = result.AsyncWaitHandle.WaitOne(TimeSpan.FromMilliseconds(150));
                    if (!connected) return false;
                    client.EndConnect(result);
                    return true;
                }
            }
            catch
            {
                return false;
            }
        }
    }
}
