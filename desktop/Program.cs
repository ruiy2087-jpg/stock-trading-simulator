using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net.Http;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

[assembly: AssemblyTitle("炒股模拟器")]
[assembly: AssemblyProduct("炒股模拟器")]
[assembly: AssemblyVersion("1.2.1.0")]

internal sealed class TerminalWindow : Form
{
    private const string ServiceUrl = "http://127.0.0.1:8740/";
    private const string ChineseTitle = "炒股模拟器";
    private const string EnglishTitle = "Stock Trading Simulator";
    private static readonly Color Surface = Color.FromArgb(10, 16, 27);
    private static readonly Color Header = Color.FromArgb(14, 23, 37);
    private static readonly Color Foreground = Color.FromArgb(232, 238, 248);
    private readonly string root;
    private readonly Label status;
    private readonly WebView2 view;
    private static readonly HttpClient client = new HttpClient(new HttpClientHandler { UseProxy = false })
    {
        Timeout = TimeSpan.FromMilliseconds(1500)
    };

    private TerminalWindow(string projectRoot)
    {
        root = projectRoot;
        Text = ChineseTitle;
        StartPosition = FormStartPosition.CenterScreen;
        MinimumSize = new Size(760, 570);
        var display = Screen.PrimaryScreen.WorkingArea;
        Size = new Size(Math.Min(1460, display.Width), Math.Min(980, display.Height));
        BackColor = Surface;
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);

        status = new Label
        {
            Dock = DockStyle.Fill,
            ForeColor = Color.FromArgb(214, 226, 247),
            Font = new Font("Microsoft YaHei UI", 12),
            TextAlign = ContentAlignment.MiddleCenter,
            Text = "正在启动炒股模拟器…\nStarting Stock Trading Simulator…"
        };
        view = new WebView2 { Dock = DockStyle.Fill, Visible = false, DefaultBackgroundColor = BackColor };
        Controls.Add(view);
        Controls.Add(status);
        Shown += OnShown;
    }

    private enum WindowAttribute
    {
        UseDarkMode = 20,
        BorderColor = 34,
        CaptionColor = 35,
        TextColor = 36
    }

    [DllImport("dwmapi.dll", ExactSpelling = true)]
    private static extern int DwmSetWindowAttribute(
        IntPtr window, WindowAttribute attribute, ref int value, int size);

    protected override void OnHandleCreated(EventArgs args)
    {
        base.OnHandleCreated(args);
        if (SystemInformation.HighContrast) return;
        SetFrameAttribute(WindowAttribute.UseDarkMode, 1);
        SetFrameAttribute(WindowAttribute.BorderColor, ColorTranslator.ToWin32(Surface));
        SetFrameAttribute(WindowAttribute.CaptionColor, ColorTranslator.ToWin32(Header));
        SetFrameAttribute(WindowAttribute.TextColor, ColorTranslator.ToWin32(Foreground));
    }

    private void SetFrameAttribute(WindowAttribute attribute, int value)
    {
        DwmSetWindowAttribute(Handle, attribute, ref value, sizeof(int));
    }

    [STAThread]
    private static void Main()
    {
        var root = Path.GetFullPath(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "..", ".."));
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new TerminalWindow(root));
    }

    private async void OnShown(object sender, EventArgs args)
    {
        try
        {
            await EnsureService();
            if (IsDisposed) return;
            var profile = Path.Combine(root, "data", "webview2");
            var environment = await CoreWebView2Environment.CreateAsync(null, profile);
            if (IsDisposed) return;
            await view.EnsureCoreWebView2Async(environment);
            if (IsDisposed) return;
            var browser = view.CoreWebView2;
            browser.DocumentTitleChanged += (source, change) =>
            {
                Text = browser.DocumentTitle == EnglishTitle ? EnglishTitle : ChineseTitle;
            };
            browser.NavigationStarting += (source, navigation) =>
            {
                Uri address;
                navigation.Cancel = !Uri.TryCreate(navigation.Uri, UriKind.Absolute, out address) ||
                    address.Scheme != Uri.UriSchemeHttp || address.Host != "127.0.0.1" || address.Port != 8740;
            };
            browser.NewWindowRequested += (source, request) => request.Handled = true;
            browser.NavigationCompleted += (source, navigation) =>
            {
                if (navigation.IsSuccess)
                {
                    status.Visible = false;
                    view.Visible = true;
                    view.Focus();
                }
                else
                {
                    ShowError("无法打开程序页面，请关闭窗口后重新启动。\nCould not open the app. Close the window and try again.");
                }
            };
            browser.Navigate(ServiceUrl);
        }
        catch (WebView2RuntimeNotFoundException error)
        {
            WriteError(error);
            ShowError("启动需要 Microsoft Edge WebView2 Runtime。\nMicrosoft Edge WebView2 Runtime is required.");
        }
        catch (Exception error)
        {
            WriteError(error);
            ShowError("程序启动失败，请查看 data 文件夹中的 desktop.log。\nStartup failed. See data\\desktop.log.");
        }
    }

    private async Task EnsureService()
    {
        if (await IsServiceRunning()) return;
        var python = Path.Combine(root, ".venv", "Scripts", "python.exe");
        if (!File.Exists(python))
            throw new FileNotFoundException("未找到交易台的 Python 运行环境。", python);

        using (var service = Process.Start(new ProcessStartInfo
        {
            FileName = python,
            Arguments = "-X utf8 app.py --no-browser",
            WorkingDirectory = root,
            UseShellExecute = false,
            CreateNoWindow = true,
        }))
        {
            var deadline = DateTime.UtcNow.AddSeconds(20);
            while (DateTime.UtcNow < deadline)
            {
                if (await IsServiceRunning()) return;
                if (service != null && service.HasExited) break;
                await Task.Delay(320);
            }
        }
        throw new InvalidOperationException("本机行情服务未能启动或端口 8740 已被占用。");
    }

    private static async Task<bool> IsServiceRunning()
    {
        try
        {
            var body = await client.GetStringAsync(ServiceUrl + "api/status");
            return body.Contains("\"app\": \"three-market-terminal\"");
        }
        catch (HttpRequestException) { return false; }
        catch (TaskCanceledException) { return false; }
    }

    private void ShowError(string message)
    {
        if (IsDisposed) return;
        view.Visible = false;
        status.Text = message;
        status.Visible = true;
    }

    private void WriteError(Exception error)
    {
        var directory = Path.Combine(root, "data");
        try
        {
            Directory.CreateDirectory(directory);
            File.AppendAllText(Path.Combine(directory, "desktop.log"),
                DateTimeOffset.Now.ToString("o") + " " + error + Environment.NewLine);
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }
}
