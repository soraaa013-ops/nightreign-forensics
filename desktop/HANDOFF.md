# 黑夜君临工具 · Windows 交接

版本为 desktop-v0.1.3。桌面识别是首个测试版。Windows 实机验收请按下面的顺序操作。[下载两个 ZIP](https://github.com/soraaa013-ops/nightreign-forensics/releases/tag/desktop-v0.1.3)

## 断网打开网页

1. 下载 `nightreign-offline.zip`，右键「全部解压」。
2. 双击顶层的 **打开网页.html**，使用新版 Edge、Chrome 或 Firefox。地图、商店、遗物和图片随包提供。
3. 如果浏览器限制本地脚本，双击 **Offline.exe**。它会启动仅监听本机的网页服务并打开默认浏览器。使用期间保留启动窗口。macOS 和 Linux 也可以运行 `python3 open-local.py`。

两个包都包含整套网页。直接打开文件时，地图与遗物分别在各自页面显示。通过启动器打开时，可以在同一页来回切换。

## 游戏内使用

1. 在 Windows 10 2004 或更高版本、Windows 11 的 x64 电脑上，完整解压 `nightreign-windows-x64.zip`。保留 `engine`、`runtime`、`web` 与两个 EXE 的相对位置。程序使用系统的 .NET Framework 4.x，包内已带识别运行时。Windows N 版需有系统媒体功能包。
2. 运行 **NightreignMap.exe**。想先核对一张地图时，点「测试截图」选择 PNG、JPG 或 BMP。预览会显示识别出的中文标记和候选数。
3. 将游戏设为**无边框窗口或窗口模式**，点「开始识别」，切回游戏并打开地图。客户端只读取前台 `nightreign.exe` 客户区的可见画面。截图在本机内存中处理。
4. 缩放或拖动时旧标记会暂时收起，画面稳定并重新定位后再画。叠加层允许鼠标穿透，可继续直接操作游戏。切出游戏会隐藏叠加层。
5. 「打开本地地图」会带入最近一次成功识别的地形和能传递的建筑线索。可以继续手动补夜王、出生点等条件。开始另一局前点「新一局」；「暂停识别」停止读取屏幕。

## 怎样看结果

- 通过地形纹理对齐视图，再在据点位置读取可见建筑图标。当前识别营地、要塞、遗迹、大教堂、洞窟和村落。夜王、出生点、玩家标点和商店库存仍可在网页手动填写。
- 同一区域可能被多种地形共用。只看到这一块时，客户端会保留候选；可以先缩小地图让更多地形入镜。相邻缩放视图保留兼容的证据。未识别到地图、切出窗口或重置后，下一次识别重新收集。
- 候选共同支持的点位才会标明内容；只剩一份时可标两夜圈心，腐败森林的已知增益也可标出。置信度不足或线索冲突时会清掉叠加标记。
- 网页的地形筛选可表达一个确定地形。桌面仅排除了部分地形时，打开网页会先带入可表达的线索，候选数可能比桌面多。

## Windows 实机验收

| 场景 | 操作与预期 |
| --- | --- |
| 离线包 | 完整解压，断网双击「打开网页.html」。筛夜王，打开商店查货，切到遗物页填示例。三处都应给出结果。 |
| 全图与放大 | 同一局留下全图、放大、进一步放大三张原始截图。在「测试截图」依次打开，检查同一座要塞的标记是否跟随建筑。三张单独测试时，各自只使用该图的证据。 |
| 实时叠加 | 开游戏地图，缩放、向四个方向拖动再停下。标记应在新位置出现；关闭地图或 Alt+Tab 后不应留在桌面。 |
| 显示环境 | 测自己的游戏分辨率、显示缩放与所在显示器。有第二屏时，把游戏移到另一屏再试，留意是否出现固定偏移。 |
| 误识别 | 选一张战斗画面和一张菜单截图。应显示未识别到地图。只露出局部纹理、出现大块遮挡时允许暂时无标记。 |
| 新一局 | 点「新一局」再打开不同地形，确认前局线索没有沿用。 |

等待前台窗口时，检查游戏是否在前台以及任务管理器中是否为 `nightreign.exe`。如果截图测试正常而游戏内始终不显示，优先核对窗口模式、Windows 版本和游戏所在显示器。反馈时请附原始截图、游戏分辨率、Windows 缩放比例、窗口模式、客户端状态文字，以及哪个点应在哪里。21 组缩放、平移合成测试中，七张地图的测试锚点最大偏差为 0.26 像素。真实游戏中的偏差仍待 Windows 实机验收。

## 维护与重建

- `desktop/Client.cs`、`Capture.cs` 负责窗口、可见画面采集和透明叠加。`LocalWeb.cs` 同时用于离线启动器和桌面客户端，仅提供随包网页文件。
- `recognition.py` 使用 SIFT 特征、RANSAC 拟合与局部图像相关度区分地形，再用不同尺寸的图标模板取得建筑线索。识别使用随包的七张底图和同一份 520 布局目录。
- `worker.py` 通过匿名管道接收画面并返回结果。`build.py` 校验依赖 SHA-256、编译两个可执行文件、预计算地图特征并打包。`file_web.py` 生成适用于 file:// 的浏览器入口。
- 在仓库根目录使用 Python 3、mono-devel 的 mcs 编译器和 .NET Framework 4.7.2 参考程序集。构建命令如下。

```sh
python3 -m venv .venv-build
.venv-build/bin/pip install numpy==2.2.6 opencv-python-headless==4.12.0.88
.venv-build/bin/python desktop/test_recognition.py
.venv-build/bin/python desktop/build.py --cache /tmp/nightreign-deps --output /tmp/nightreign-release
npm test
```

OpenCV 官方组织维护的图像处理库为 Apache-2.0；NumPy 项目使用 BSD-3-Clause；CPython 由 Python 核心团队维护，使用 PSF 许可。2026-12-06 查询上游，分别为 91,857、33,650 和 78,015 stars。客户端使用传统图像匹配，没有模型权重。包内保留依赖许可、网页资源来源和游戏资产声明。[OpenCV](https://github.com/opencv/opencv) · [NumPy](https://github.com/numpy/numpy) · [CPython](https://github.com/python/cpython)

地图插图交叉验证使用官方入门指南第 14 页的 Limveld 地图。指南未打入下载包。窗口采集排除使用 Windows 的 SetWindowDisplayAffinity。[官方指南](https://media-center.bandainamcoent.eu/games/elden-ring-nightreign/ERN_FuturePress_StarterGuide.pdf) · [Windows 文档](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowdisplayaffinity)

### 发布包复核

解压后可在客户端目录运行 `runtime\python.exe -B windows-smoke.py`。先退出已运行的本地工具，释放 41953 端口。此检查会启动随包识别进程与桌面主程序，读取内置参考图、排除一张空白图，并通过本地网页服务检查 520 份档案。GitHub Actions 的 Windows 验证使用同一份已发布 ZIP。实际游戏画面、DPI、显示器与叠加位置仍按上方表格验收。

### v0.1.2 验证记录

已从 GitHub 下载最终两个 ZIP 并核对 SHA-256。Chromium 和 Firefox 使用解压后的「打开网页.html」完成地图筛选、商店检索、遗物检测和刷新恢复，测试期间 HTTP 请求数为零。Windows Server 2022 测试机已从发布包启动 NightreignMap.exe，验证桌面程序调用随包引擎读取截图、拒绝非地图画面，并通过本地服务读取 520 份布局。官方指南地图上的一处要塞将候选从 240 缩到 33，连续放大后保留该线索。[Windows 发布包测试记录](https://github.com/soraaa013-ops/nightreign-forensics/actions/runs/47605261149)

待实测的部分是 Windows 玩家电脑上的真实游戏捕获与透明叠加，尤其是不同显示器 DPI、快速拖动、极端缩放和受遮挡的建筑图标。
