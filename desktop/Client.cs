using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;

public class Mark { public int x {get;set;} public int y {get;set;} public string text {get;set;} }
public class Result {
    public string status {get;set;} public Mark[] marks {get;set;}
    public Dictionary<string,object> state {get;set;} public string error {get;set;}
}
class Engine : IDisposable {
    Process child;
    readonly JavaScriptSerializer json = new JavaScriptSerializer();
    public Result Read(Bitmap frame, bool reset) {
        if (child == null || child.HasExited) {
            Dispose();
            var root = AppDomain.CurrentDomain.BaseDirectory;
            child = Process.Start(new ProcessStartInfo(Path.Combine(root,"runtime","python.exe"), "-B -u engine/worker.py") {
                WorkingDirectory=root, UseShellExecute=false, CreateNoWindow=true,
                RedirectStandardInput=true, RedirectStandardOutput=true, RedirectStandardError=true
            });
            child.ErrorDataReceived += (s,e) => { if(e.Data != null) Trace.WriteLine(e.Data); };
            child.BeginErrorReadLine();
        }
        var pipe = child.StandardInput.BaseStream;
        using (var data = new MemoryStream()) {
            frame.Save(data, ImageFormat.Bmp);
            if (reset) pipe.Write(new byte[4],0,4);
            var length=BitConverter.GetBytes((uint)data.Length);
            pipe.Write(length,0,4); data.WriteTo(pipe); pipe.Flush();
        }
        var line = child.StandardOutput.ReadLine();
        if (line == null) throw new IOException("识别引擎已退出，请检查文件是否完整。Windows N 版本需要媒体功能包。");
        return json.Deserialize<Result>(line);
    }
    public void Dispose() {
        if(child == null) return;
        try { if (!child.HasExited) child.Kill(); } catch (InvalidOperationException) {}
        child.Dispose(); child=null;
    }
}
class Overlay : Form {
    public Mark[] Marks = new Mark[0];
    public Overlay() {
        FormBorderStyle=FormBorderStyle.None; StartPosition=FormStartPosition.Manual; ShowInTaskbar=false;
        TopMost=true; BackColor=Color.Magenta; TransparencyKey=Color.Magenta; DoubleBuffered=true;
    }
    protected override CreateParams CreateParams {
        get { var p=base.CreateParams; p.ExStyle |= 0x80000 | 0x20 | 0x80 | 0x08000000; return p; }
    }
    protected override bool ShowWithoutActivation { get {return true;} }
    public void Present(Rectangle rect, Mark[] marks) {
        if(marks.Length == 0) {Hide(); return;}
        Bounds=rect; Marks=marks;
        if (!Visible) {
            if (!GameCapture.SetWindowDisplayAffinity(Handle,0x11))
                throw new InvalidOperationException("系统无法排除叠加层截图，请使用 Windows 10 2004 或更高版本的窗口化游戏。");
            Show();
        }
        Invalidate();
    }
    protected override void OnPaint(PaintEventArgs e) { Draw(e.Graphics,Marks,ClientRectangle); }
    public static void Draw(Graphics g, Mark[] marks, Rectangle bounds) {
        float size=Math.Max(12, Math.Min(22,bounds.Height/75f));
        using(var font=new Font("Microsoft YaHei UI",size,FontStyle.Bold,GraphicsUnit.Pixel))
        using(var pen=new Pen(Color.Gold,2)) {
            var used=new List<RectangleF>();
            foreach(var m in marks) {
                g.DrawEllipse(pen,m.x-4,m.y-4,8,8);
                var measure=g.MeasureString(m.text,font);
                float x=Math.Max(0,Math.Min(m.x+7,bounds.Width-measure.Width-4));
                foreach(int offset in new[]{-1,0,1,-2}) {
                    var box=new RectangleF(x,m.y+offset*(measure.Height+2),measure.Width+4,measure.Height+2);
                    if(box.Top<0 || box.Bottom>bounds.Height || used.Exists(b=>b.IntersectsWith(box))) continue;
                    used.Add(box); g.FillRectangle(Brushes.Black,box); g.DrawString(m.text,font,Brushes.White,box.X+2,box.Y); break;
                }
            }
        }
    }
}
class Client : Form {
    readonly Engine engine=new Engine();
    readonly LocalWeb web=new LocalWeb();
    readonly Overlay overlay=new Overlay();
    readonly Timer timer=new Timer {Interval=140};
    readonly Button start=new Button(), inspect=new Button(), map=new Button(), clear=new Button();
    readonly Label status=new Label {AutoSize=true,MaximumSize=new Size(480,0)};
    readonly JavaScriptSerializer json=new JavaScriptSerializer();
    bool running,busy,reset=true; int revision;
    Rectangle lastBounds; byte[] previous, processed; string query="";
    public Client() {
        Text="黑夜君临 · 地图识别"; ClientSize=new Size(510,175);
        FormBorderStyle=FormBorderStyle.FixedDialog; MaximizeBox=false;
        var row=new FlowLayoutPanel {Dock=DockStyle.Top, AutoSize=true, Padding=new Padding(12)};
        foreach(var b in new[]{start,inspect,map,clear}) {b.AutoSize=true; b.Height=32; row.Controls.Add(b);}
        start.Text="开始识别"; inspect.Text="测试截图"; map.Text="打开本地地图"; clear.Text="新一局";
        Controls.Add(row); status.Location=new Point(16,78); Controls.Add(status);
        status.Text="切到游戏后打开地图，使用无边框或窗口模式。";
        start.Click+=(s,e)=>{ running=!running; Reset(); start.Text=running?"暂停识别":"开始识别";
            status.Text=running?"等待前台游戏窗口":"已暂停"; };
        inspect.Click+=async(s,e)=>await Inspect();
        clear.Click+=(s,e)=>{ Reset(); query=""; status.Text="已清除上局线索"; };
        map.Click+=(s,e)=>web.Browse(query);
        timer.Tick+=async(s,e)=>await Tick(); timer.Start();
    }
    void Reset() {revision++; previous=processed=null; reset=true; overlay.Hide(); lastBounds=Rectangle.Empty;}
    void State(Result r) {
        status.Text=r.status;
        query=r.state==null?"":"?q="+Uri.EscapeDataString(json.Serialize(r.state));
    }
    async Task Tick() {
        if(!running) return;
        try {
            var rect=GameCapture.Game();
            if(rect.Width<240 || rect.Height<180) {
                if(!lastBounds.IsEmpty) Reset();
                status.Text="等待前台游戏窗口"; return;
            }
            if(rect!=lastBounds) {Reset(); lastBounds=rect;}
            var sig=GameCapture.Signature(rect);
            if(GameCapture.Changed(processed,sig) && overlay.Visible) { overlay.Hide(); processed=null; }
            bool moving=GameCapture.Changed(previous,sig); previous=sig;
            if(moving || busy || !GameCapture.Changed(processed,sig)) return;
            busy=true; inspect.Enabled=false;
            try {
                int ticket=revision; bool fresh=reset; reset=false;
                status.Text="正在识别地图…";
                Result r;
                using(var frame=GameCapture.Frame(rect)) r=await Task.Run(()=>engine.Read(frame,fresh));
                if(IsDisposed || ticket!=revision || !running || GameCapture.Game()!=rect) return;
                if(GameCapture.Changed(sig,GameCapture.Signature(rect))) {reset=true; return;}
                processed=sig; State(r); overlay.Present(rect,r.marks);
            } finally {busy=false; if(!IsDisposed) inspect.Enabled=true;}
        } catch(Exception e) {running=false; Reset(); start.Text="开始识别"; status.Text=e.Message;}
    }
    async Task Inspect() {
        using(var dialog=new OpenFileDialog {Filter="地图截图|*.png;*.jpg;*.jpeg;*.bmp"}) {
            if(dialog.ShowDialog()!=DialogResult.OK || busy) return;
            Reset(); busy=true; inspect.Enabled=false;
            try {
                using(var frame=new Bitmap(dialog.FileName)) {
                    var r=await Task.Run(()=>engine.Read(frame,true));
                    if(IsDisposed) return;
                    State(r);
                    using(var marked=new Bitmap(frame))
                    using(var preview=new Form {Text=r.status,Width=960,Height=640})
                    using(var picture=new PictureBox {Dock=DockStyle.Fill,Image=marked,SizeMode=PictureBoxSizeMode.Zoom}) {
                        using(var g=Graphics.FromImage(marked)) Overlay.Draw(g,r.marks,new Rectangle(Point.Empty,marked.Size));
                        preview.Controls.Add(picture); preview.ShowDialog(this);
                    }
                }
            } catch(Exception e){status.Text=e.Message;}
            finally {busy=false; reset=true; if(!IsDisposed) inspect.Enabled=true;}
        }
    }
    protected override void OnFormClosed(FormClosedEventArgs e) {
        running=false; revision++; timer.Stop(); engine.Dispose(); overlay.Dispose(); web.Dispose(); base.OnFormClosed(e);
    }
    [STAThread] static void Main(string[] args) {
        if(args.Length==2 && args[0]=="--check-image") {
            Console.OutputEncoding=new System.Text.UTF8Encoding(false);
            try {
                using(var engine=new Engine())
                using(var image=new Bitmap(args[1]))
                    Console.WriteLine(new JavaScriptSerializer().Serialize(engine.Read(image,true)));
            } catch(Exception e) {Console.Error.WriteLine(e.Message); Environment.ExitCode=1;}
            return;
        }
        try {
            GameCapture.SetProcessDpiAwarenessContext(new IntPtr(-4));
            Application.EnableVisualStyles(); Application.Run(new Client());
        } catch(Exception e){MessageBox.Show(e.Message,"黑夜君临 · 地图识别");}
    }
}
