using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Windows.Forms;

internal static class GameCapture {
    [StructLayout(LayoutKind.Sequential)] struct Rect { public int Left, Top, Right, Bottom; }
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out int pid);
    [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h, out Rect r);
    [DllImport("user32.dll")] static extern bool ClientToScreen(IntPtr h, ref Point p);
    [DllImport("user32.dll")] static extern IntPtr GetDC(IntPtr h);
    [DllImport("user32.dll")] static extern int ReleaseDC(IntPtr h, IntPtr dc);
    [DllImport("gdi32.dll")] static extern int SetStretchBltMode(IntPtr dc, int mode);
    [DllImport("gdi32.dll")] static extern bool StretchBlt(IntPtr dst,int x,int y,int w,int h,
        IntPtr src,int sx,int sy,int sw,int sh,uint operation);
    [DllImport("user32.dll")] internal static extern bool SetProcessDpiAwarenessContext(IntPtr context);
    [DllImport("user32.dll")] internal static extern bool SetWindowDisplayAffinity(IntPtr window, uint affinity);
    public static Rectangle Game() {
        IntPtr h = GetForegroundWindow(); int pid; Rect r; var origin = new Point();
        GetWindowThreadProcessId(h, out pid);
        if (pid <= 0 || !GetClientRect(h, out r) || !ClientToScreen(h, ref origin)) return Rectangle.Empty;
        try { using (var p = Process.GetProcessById(pid))
            if (!p.ProcessName.Equals("nightreign", StringComparison.OrdinalIgnoreCase)) return Rectangle.Empty;
        } catch (Exception) { return Rectangle.Empty; }
        return Rectangle.Intersect(SystemInformation.VirtualScreen,
            new Rectangle(origin.X, origin.Y, r.Right-r.Left, r.Bottom-r.Top));
    }
    public static Bitmap Frame(Rectangle r) {
        var bitmap = new Bitmap(r.Width, r.Height, PixelFormat.Format24bppRgb);
        try { using (var g = Graphics.FromImage(bitmap))
            g.CopyFromScreen(r.Location, Point.Empty, r.Size, CopyPixelOperation.SourceCopy);
        } catch { bitmap.Dispose(); throw; }
        return bitmap;
    }
    public static byte[] Signature(Rectangle r) {
        using (var small = new Bitmap(48, 30))
        using (var g = Graphics.FromImage(small)) {
            var dst = g.GetHdc(); var src = GetDC(IntPtr.Zero);
            try {
                SetStretchBltMode(dst, 4);
                if (!StretchBlt(dst,0,0,48,30,src,r.X,r.Y,r.Width,r.Height,0x00CC0020))
                    throw new InvalidOperationException("读取游戏窗口失败");
            } finally { ReleaseDC(IntPtr.Zero,src); g.ReleaseHdc(dst); }
            var bytes = new byte[48*30];
            for (int y=0; y<30; y++) for (int x=0; x<48; x++) {
                var c = small.GetPixel(x,y); bytes[y*48+x] = (byte)((c.R+2*c.G+c.B)/4);
            }
            return bytes;
        }
    }
    public static bool Changed(byte[] a, byte[] b) {
        if (a == null || b == null) return true;
        int total=0, changed=0;
        for (int i=0;i<a.Length;i++) {
            int diff = Math.Abs(a[i]-b[i]); total+=diff; if (diff>12) changed++;
        }
        return total > a.Length*2 || changed > a.Length/16;
    }
}
