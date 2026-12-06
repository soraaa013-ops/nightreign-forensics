using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;

// Serve only packaged web assets. The loopback listener closes with the window.
internal sealed class LocalWeb : IDisposable {
    readonly Dictionary<string,string> files = new Dictionary<string,string>(StringComparer.Ordinal);
    readonly TcpListener server;
    readonly string origin;
    public LocalWeb() {
        string root = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "web");
        if (!File.Exists(Path.Combine(root, "index.html"))) throw new IOException("请先完整解压下载包。");
        foreach (string file in Directory.GetFiles(root, "*", SearchOption.AllDirectories))
            files[file.Substring(root.Length).Replace(Path.DirectorySeparatorChar, '/')] = file;
        server = new TcpListener(IPAddress.Loopback, 41953);
        try { server.Start(); } catch (SocketException) {
            server = new TcpListener(IPAddress.Loopback, 0); server.Start();
        }
        origin = "http://127.0.0.1:" + ((IPEndPoint)server.LocalEndpoint).Port;
        new Thread(Listen) { IsBackground = true }.Start();
    }
    public void Browse(string query = "") {
        Process.Start(new ProcessStartInfo(origin + "/" + query) { UseShellExecute = true });
    }
    void Listen() {
        while (true) {
            TcpClient client;
            try { client = server.AcceptTcpClient(); }
            catch (SocketException) { return; } catch (ObjectDisposedException) { return; }
            ThreadPool.QueueUserWorkItem(_ => Serve(client));
        }
    }
    static string Mime(string file) {
        switch (Path.GetExtension(file)) {
        case ".html": return "text/html; charset=utf-8";
        case ".js": return "text/javascript; charset=utf-8";
        case ".json": return "application/json; charset=utf-8";
        case ".css": return "text/css; charset=utf-8";
        case ".webp": return "image/webp";
        case ".png": return "image/png";
        default: return "application/octet-stream";
        }
    }
    void Serve(TcpClient client) {
        using (client) try {
            client.ReceiveTimeout = client.SendTimeout = 5000;
            using (NetworkStream stream = client.GetStream()) {
                // Read a bounded HTTP header. No request body or write operations are accepted.
                var header = new List<byte>(); int next;
                while (header.Count < 16384 && (next = stream.ReadByte()) >= 0) {
                    header.Add((byte)next);
                    int n = header.Count;
                    if (n >= 4 && header[n-4] == 13 && header[n-3] == 10 && header[n-2] == 13 && next == 10) break;
                }
                var line = Encoding.ASCII.GetString(header.ToArray()).Split(new[] {'\r'})[0].Split(new[] {' '});
                string path = line.Length == 3 ? line[1].Split(new[] {'?'})[0] : "";
                if (path == "/") path = "/index.html";
                string file = null;
                bool ok = (line[0] == "GET" || line[0] == "HEAD") && files.TryGetValue(path, out file);
                string response = "HTTP/1.1 " + (ok ? "200 OK" : "404 Not Found") +
                    "\r\nConnection: close\r\nContent-Type: " + (ok ? Mime(file) : "text/plain") +
                    "\r\nContent-Length: " + (ok ? new FileInfo(file).Length : 0) + "\r\n\r\n";
                byte[] bytes = Encoding.ASCII.GetBytes(response);
                stream.Write(bytes, 0, bytes.Length);
                if (ok && line[0] == "GET") using (var input = File.OpenRead(file)) input.CopyTo(stream);
            }
        } catch (IOException) {} catch (SocketException) {}
    }
    public void Dispose() { server.Stop(); }
}
