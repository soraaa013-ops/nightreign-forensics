using System;
using System.Windows.Forms;

class Offline {
    [STAThread] static void Main() {
        Application.EnableVisualStyles();
        try {
            using (var host = new LocalWeb())
            using (var window = new Form { Text = "黑夜君临 · 离线网页", ClientSize = new System.Drawing.Size(300, 105) }) {
                var open = new Button { Text = "打开本地网页", Left = 24, Top = 16, Width = 250, Height = 32 };
                open.Click += (s, e) => host.Browse();
                window.Controls.Add(open);
                window.Controls.Add(new Label { Text = "使用期间请保留此窗口。", Left = 24, Top = 64, AutoSize = true });
                window.Shown += (s, e) => host.Browse();
                Application.Run(window);
            }
        } catch (Exception e) { MessageBox.Show(e.Message, "离线网页"); }
    }
}
