# PulseDeck · 电脑伴侣

> 把手机变成电脑的状态屏、歌词屏和遥控器。一根 USB 数据线直连，手机不连 Wi-Fi 也能用。
>
> **横屏桌面面板**：App 锁定横屏，适合把手机横放在支架/桌面上；主页和歌词页在横屏下重新排成三栏/双栏布局。
>
> **1.2 新增**：两台手机/平板同时插电脑，在传输页互发文字和文件，并显示发送设备名。
>
> **1.1**：五套主题色、歌词字号、桌面时钟、电脑截屏；传输助手的图片消息会自动定位到最新一条。
>
> **免 Python 便携版**：`PulseDeck-v1.2.0-win64-portable.zip` 内置 Python 3.11 运行时和全部依赖，目标电脑不需要安装 Python，解压后直接双击 `start.bat`。
>
> **第一次使用？** 请先看 [PulseDeck 新用户教程](PulseDeck%20新用户教程.pdf)（PDF，含安装包说明与截图）。

PulseDeck 是一个 **Windows 电脑端 Agent + Android 面板 App**：
电脑负责采集真实数据、读取系统媒体会话和歌词，手机只负责漂亮地显示与遥控。
灵感来自开源项目 [PhoneBox](https://github.com/ersinkoc/phonebox) 的「本地 Agent + USB/adb reverse + 无云」思路，
PulseDeck 更轻、更聚焦：**电脑参数、同步歌词、常用遥控**，开箱即用。

![概览](screenshots/home.png)
![歌词](screenshots/lyrics.png)

---

## 能做什么

### 0. 横屏全屏桌面面板
- App 使用 `sensorLandscape` 锁定横屏，旋转手机不会跳回竖屏
- 默认隐藏系统状态栏和导航栏，从屏幕边缘滑动可临时唤出
- **导航目录固定在屏幕左侧**，纵向排列：概览 / 歌词 / 性能 / 进程 / 工具
- 顶部正中常驻大号当前时间与日期（跟随手机本地时间，每秒刷新）
- **轻触顶部时间进入桌面时钟**：大字时间、日期、当前歌曲、CPU / 内存 / 网络 / 电量，轻触退出
- **右上角齿轮打开「外观与设置」**：五套主题色、歌词字号、时钟显示秒、界面动效、屏幕常亮
- 概览“剪贴板”下方新增「打开网址」快捷方式：读取手机剪贴板里的链接，在电脑默认浏览器打开
- **「打开网址」下方新增「截取电脑屏幕」快捷按钮**：点一下直接截取电脑全屏，并在手机上打开预览
- 概览底部新增「电脑任务栏」：显示电脑可见窗口，点一下即可把该窗口切到前台
- 主页：左侧播放器，中间实时指标，右侧系统状态与快捷操作
- 歌词：左侧控制，右侧大字滚动歌词
- 性能 / 工具：双栏卡片式布局，向上滑动查看更详细的内容
- 进程：独立全屏页，显示前 40 个进程，支持按 CPU / 内存排序和一键释放内存

### 1. 电脑状态，一眼掌握
- CPU 总占用、每核心占用、频率、线程数
- 内存 / 交换分区、磁盘容量与读写速度
- NVIDIA GPU 占用、显存、温度、功耗（通过 `nvidia-smi`）
- 网络实时上下行、网络延迟（TCP 探测）
- 电池、在线时长、进程数量、占用最高的进程
- 90 秒负载曲线、每核心柱状图
- 独立进程页：前 40 个进程，CPU / 内存排序，显示 PID 与占用
- 播放器和歌词页进度条上方新增 32 段实时频谱；歌词页新增电脑音量/静音控制
- 一键内存清理：整理后台进程工作集，不结束程序；显示清理时间与释放量

### 2. 电脑正在播放的歌词
- 读取 Windows「系统媒体控件」的当前歌曲、歌手、专辑、进度
- 自动从 [LRCLIB](https://lrclib.net) 匹配逐行同步歌词，本地缓存
- 大字号歌词滚动、当前行高亮、点歌词跳转
- 歌词延迟微调（±0.3s）、手动重新匹配
- 没有逐行歌词时自动显示纯文本歌词；纯音乐有单独提示
- 支持网易云、QQ 音乐、Spotify、Windows Media Player 等**会出现在 Windows 媒体控件里的播放器**

### 3. 手机遥控电脑
- 播放 / 暂停、上一首 / 下一首、拖动进度
- 播放器与歌词界面显示实时 32 段频谱（Windows 音频回环，仅本机计算，不保存音频）
- 电脑系统音量、静音已移到歌词界面
- 一键锁定电脑、关闭显示器（二次确认）
- 把手机剪贴板发到电脑，或读取电脑剪贴板
- **电脑截屏**：一键截取电脑全屏画面，在手机上预览、保存到 `Download/PulseDeck/`
- 文件传输助手：手机和电脑在同一个聊天里互发文字和文件，网页/桌面快捷启动
- 在电脑浏览器打开手机粘贴的链接

### 4. 文件传输助手（电脑 ↔ 手机）
- 像微信「文件传输助手」一样，在同一个聊天里双向发文字、发文件
- 电脑端：双击桌面「PulseDeck 传输助手」，或打开 `http://127.0.0.1:18765/transfer`
- 手机端：PulseDeck 左侧「传输」页；手机发的内容会实时出现在电脑网页，反之亦然
- 聊天记录和文件持久化在电脑的 `data\transfer\`
- 从网页或手机下载的文件保存到手机 `Download/PulseDeck/`
- 只走本机回环 / USB，不经过公网
- 桌面快捷方式由 `create_transfer_shortcut.bat` 创建；`open_transfer.bat` 可在服务未启动时拉起服务并打开网页

### 5. 概览右划：快捷启动
- 在概览页从左向右划，进入「快捷启动」页；向左划或点左上角返回
- 自动读取 Windows 开始菜单里的软件，默认放入常用应用
- 点应用卡片即可在电脑上启动对应软件
- 点「管理」可搜索、添加、移除任意已安装软件，选择结果保存在电脑
- 只显示应用名称，不把本地安装路径发送给手机

### 6. 稳定与省心
- **USB 直连**：通过 `adb reverse` 把电脑的 `127.0.0.1:18765` 映射到手机，无需 Wi-Fi、无需配 IP、不经过公网
- **插线即连**：登录后隐藏启动，约 1 秒检测 USB，自动建立通道、唤醒并打开 App
- `start.bat` 仍保留，用于手动启动和查看日志
- WebSocket 自动重连、心跳、断线恢复；手机端常亮屏幕
- 独立本机预览：浏览器打开 `http://127.0.0.1:18765`，用同一套界面查看（演示模式）
- 所有静态资源本地打包，不依赖 CDN；除歌词外不联网

### 7. 桌面时钟、主题与电脑截屏
- **桌面时钟**：轻触顶部时间，或工具页「电脑操作 → 桌面时钟」；显示大字时间、日期、当前歌曲、CPU / 内存 / 网络 / 电量
- 时钟画面每分钟轻微移动几像素，减少 OLED 烧屏；轻触任意位置退出
- **外观设置**：主题色（薄荷 / 冰川 / 紫罗兰 / 暖橙 / 玫瑰）、歌词字号（小 / 标准 / 大 / 超大）、时钟显示秒、关闭界面动效、屏幕常亮
- 设置只保存在手机本地（`localStorage`），换主题不会影响深色底与数据
- **电脑截屏**：工具页「电脑屏幕」或首页「截取电脑屏幕」快捷按钮，一键截取全屏，手机内预览、再拍一张、保存到 `Download/PulseDeck/`
- 截屏图片经 USB 回到手机，不上传；电脑端在 `data\screens\` 保留最近 24 张
- 演示模式下截屏会生成一张模拟桌面，方便先体验再连接真机

### 8. 两台手机 / 平板：有线互传
- 两台设备都插在同一台电脑上，由电脑做 USB 中转；不需要 Wi-Fi
- 传输页顶部显示两台设备；手机 A 发的文字/文件，平板 B 在同一个聊天里直接收到
- 每条消息显示发送设备名（如 `Xiaomi 2211133C · W0K2`），自己的消息靠右、对方的靠左
- 手机 A 发文件后，平板 B 可在同一个聊天里直接下载；文件保存在电脑 `data\transfer\`
- 两台设备都通过 USB 连接，数据只在电脑本机中转
- 注意：**一根 USB 线直接连两台手机**需要其中一台做 USB Host/OTG，普通 Android App 无法稳定实现；本项目用电脑做中转

---

## 界面

> 以下为横屏演示模式截图，导航目录位于屏幕左侧。主页、歌词页、进程页一屏放下；性能页和工具页可上下滑动查看更多。系统状态栏/导航栏在 App 中默认隐藏。

| 概览 | 歌词 |
|---|---|
| ![概览](screenshots/home.png) | ![歌词](screenshots/lyrics.png) |

| 性能 | 进程与清理 |
|---|---|
| ![性能](screenshots/perf.png) | ![进程与清理](screenshots/processes.png) |

| 工具 | 传输助手（手机） |
|---|---|
| ![工具](screenshots/tools.png) | ![传输助手](screenshots/transfer.png) |

| 快捷启动 | 管理快捷启动 |
|---|---|
| ![快捷启动](screenshots/launcher.png) | ![管理快捷启动](screenshots/launcher-manage.png) |

| 传输助手（电脑网页） | |
|---|---|
| ![电脑网页传输助手](screenshots/transfer-pc.png) | |

| 桌面时钟 | 外观与设置 |
|---|---|
| ![桌面时钟](screenshots/ambient.png) | ![外观与设置](screenshots/settings.png) |

| 电脑截屏 | |
|---|---|
| ![电脑截屏](screenshots/pc-screen.png) | |

---

## 快速开始

### 你需要
- Windows 10 / 11（x64）
- Python **3.11 – 3.12**（64 位，安装时勾选 **Add Python to PATH**）— **仅标准版需要；便携版不需要**
- Android 手机（建议 Android 8+，需要系统 WebView 较新）
- **可选：第二台手机 / 平板**（用于双机互传，两台都插同一台电脑）
- 一根**能传数据**的 USB 线（很多充电线只能供电）
- 手机开启「开发者选项 → USB 调试」

### 第 1 步：安装电脑端依赖

**使用便携版？** 跳过这一步。解压 `PulseDeck-v1.2.0-win64-portable.zip` 后直接双击 `start.bat`；
包内 `runtime\` 已带 Python 3.11 和全部依赖，`start.bat` 会自动使用它。

**标准版：** 双击 **`setup.bat`**。它会用系统 Python 安装：

```
fastapi uvicorn psutil winsdk pycaw httpx python-multipart numpy soundcard Pillow
```

看到「安装完成」即可。

> 本项目目前不会自动创建 venv，依赖安装在当前 Python 环境里。若你使用多套 Python，
> 请确认 `python --version` 是 3.11 – 3.12，并在同一个解释器里运行 `setup.bat` 和 `start.bat`。

### 第 2 步：把 App 装到手机

1. 手机：设置 → 关于手机 → 连续点「版本号」7 次，进入开发者模式
2. 手机：设置 → 系统 → 开发者选项 → 打开 **USB 调试**
   - 小米 / 红米 / POCO 还需要打开 **USB 安装**；部分系统需要登录小米账号
   - 华为 / 荣耀：部分机型需要允许「仅充电时允许 ADB 调试」
3. 用数据线连接电脑，手机上弹出「允许 USB 调试吗？」→ 勾选「始终允许」→ 确定
4. 双击 **`install.bat`**

脚本会：
- 调用自带 `pc\adb\adb.exe` 检测手机
- 安装根目录的 `PulseDeck.apk`
- 建立 `adb reverse tcp:18765 tcp:18765`
- 尝试打开手机上的 PulseDeck

如果安装时手机弹出确认框，请在手机上点「安装 / 继续」。

### 第 3 步：插线即用

**不需要每次双击 `start.bat`。**

- 电脑登录后，后台会自动隐藏启动 PulseDeck Agent（启动项：`PulseDeck USB`）
- 插上 USB 数据线后约 1 秒检测到手机，自动建立 `adb reverse`、唤醒手机并打开 App
- 拔插数据线或 `adb reverse` 丢失时，会在约 1–2 秒内自动恢复
- 首次连接如果手机弹出「允许 USB 调试」，勾选「始终允许」并确定一次即可
- 需要看日志或手动排障时，仍可双击 `start.bat`

### 第 4 步（可选）：管理自动连接

- 需要重新启用：双击 **`install_quick_connect.bat`**
- 取消：删除 Windows 启动文件夹里的 **`PulseDeck USB.lnk`**（或运行 `remove_autostart.bat`）
- 成功后手机顶部显示 **USB · 已连接**

---

## 文件说明

| 文件 / 目录 | 作用 |
|---|---|
| `PulseDeck.apk` | Android 手机端 App（debug 签名，可直接侧载） |
| `PulseDeck 新用户教程.pdf` / `.html` | 新用户安装、连接、功能与排障教程 |
| `start.bat` | 启动电脑端服务；有 `runtime\` 时优先使用内置 Python |
| `install.bat` | 通过 adb 安装 APK 到手机 |
| `check_device.bat` | 查看当前连接的手机和授权状态 |
| `setup.bat` | 标准版安装 Python 依赖；便携版会自动跳过 |
| `install_quick_connect.bat` | 开启/修复登录后自动连接（无窗口） |
| `pc\start_hidden.vbs` | 隐藏窗口启动电脑端 Agent |
| `open_transfer.bat` / `打开传输助手.url` | 启动或打开电脑网页版传输助手 |
| `create_transfer_shortcut.bat` | 重新创建桌面「PulseDeck 传输助手」快捷方式 |
| `install_autostart.bat` / `remove_autostart.bat` | 开机自启 / 取消 |
| `pc\server.py` | 电脑端主服务（FastAPI + WebSocket） |
| `pc\core\` | 指标采集、媒体会话、歌词、音量、剪贴板、截屏、ADB |
| `pc\adb\` | 自带 Android Platform-Tools 的 adb（Windows） |
| `runtime\` | 便携版内置的 Python 3.11 运行时（标准版没有此目录） |
| `web\` | 手机界面（同时作为电脑端本地预览） |
| `data\lyrics\` | 歌词缓存（自动生成） |
| `data\uploads\` | 手机传来的文件（自动生成） |
| `data\transfer\` | 传输助手聊天记录与文件（自动生成） |
| `data\launcher\` | 快捷启动应用选择（自动生成） |
| `data\screens\` | 电脑截屏（最近 24 张，自动生成） |
| `app\` | Android 工程源码（WebView 壳 + Gradle） |

---

## 工作原理

```
┌────────────────────┐        USB 数据线         ┌─────────────────────────┐
│  Android App        │   adb reverse tcp:18765  │  Windows PC Agent        │
│  WebView + 本地界面 │ ◄──────────────────────► │  FastAPI + WebSocket     │
│  127.0.0.1:18765    │     （不经过 Wi-Fi）      │  127.0.0.1:18765         │
└────────────────────┘                           └───────────┬─────────────┘
                                                             │
                        psutil / winsdk SMTC / pycaw / LRCLIB
```

- 电脑端只监听 **127.0.0.1**，不开放局域网端口。
- `adb reverse` 把手机的 `127.0.0.1:18765` 转发到电脑的 `127.0.0.1:18765`，数据走 USB。
- 手机 App 的界面资源打包在 APK 内，因此断线时仍能看到界面和连接提示。
- 电脑端负责所有取数、歌词匹配和系统操作；手机只发指令。

### 为什么不做 Wi-Fi？
本项目的目标就是「插线即用」：没有 IP 输入、没有防火墙弹窗、不依赖路由器。
如果你需要 Wi-Fi / Tailscale / 多电脑切换 / 可视化小组件编辑器，推荐直接使用
[PhoneBox](https://github.com/ersinkoc/phonebox)。

---

## 媒体与歌词支持

### 能读到什么
PulseDeck 读取的是 **Windows 系统媒体会话**（和 Win11 音量弹窗上方的媒体控制是同一份数据）。
因此：

- Spotify、Windows Media Player、QQ 音乐、网易云音乐、酷狗、foobar2000、Chrome/Edge 中的部分网页播放器：通常可用
- VLC 3、部分老播放器：可能完全不出现在系统媒体控件里，PulseDeck 也就读不到
- 某些播放器只提供歌名/歌手，不提供时长或进度，进度条会停在 0
- 部分播放器（例如 Windows 自带 Media Player）会接受「跳转进度」请求但实际不移动；这是播放器侧限制，PulseDeck 无法绕过
- 系统媒体控件只显示「最近活跃」的播放器；同时开多个播放器时可能选错，关掉多余的即可

### 歌词
- 通过 LRCLIB 的公开 API 匹配，**需要电脑联网**（手机不需要联网）
- 首次匹配成功后缓存在 `data\lyrics\`，以后离线也能显示
- 找不到逐行歌词时显示纯文本；纯音乐显示「纯音乐」
- 歌词可能和现场版/翻唱版对不上，可用歌词页底部的 `−0.3s / +0.3s` 微调
- 目前没有接入 QQ 音乐/网易云账号，也不下载音频

---

## 实测环境

- Windows 11 Pro / Intel Core Ultra 9 185H / RTX 4060
- Xiaomi 13（2211133C），Android 15，Android System WebView 131
- 已验证：USB 自动连接、adb reverse、自动唤醒并打开 App、横屏布局、沉浸式全屏、40 进程显示与排序、内存清理（实测释放 411 MB）、真实媒体会话与歌词、播放控制、双向剪贴板、WebView 文件上传、断线重连、屏幕熄灭后重新启动 App 自动亮屏
- v1.1.0 验证：五套主题色、歌词字号、桌面时钟、电脑截屏与保存到手机、传输助手图片消息自动定位
- v1.2.0 新增验证：手机 + 平板同时 USB 连接、双向文字/文件互传、发送设备名显示

> 手机如果没有开启「USB 调试（安全设置）」，MIUI 会阻止 `adb shell input` 注入；
> 本项目改为让 Activity 自己调用 `setTurnScreenOn` / `setShowWhenLocked`，不依赖该权限。

## 常见问题

### 手机 App 一直显示「正在寻找电脑」
1. 电脑端服务是否在运行？（登录后会自动隐藏启动；手动可运行 `start.bat` 看日志）
2. 运行 `check_device.bat`，看手机是否显示为 `device`；如果是 `unauthorized`，在手机上点「允许 USB 调试」
3. 换一根**数据线**，或换电脑上的另一个 USB 口
4. 手机 USB 用途选择「传输文件 / MTP」（部分机型需要）
5. 在 App 里点「连接诊断」查看 USB 通道和错误信息

PulseDeck 现在使用独立的 `data\adb-tmp` 作为 adb 临时目录；如果 adb server 因旧日志或残留进程卡住，会自动执行 `kill-server` 再重启。电脑重启后需要先登录 Windows，后台 Agent 才会启动。

### `install.bat` 报 `INSTALL_FAILED_USER_RESTRICTED`
小米/红米/POCO 常见。打开开发者选项里的 **USB 安装**，部分系统还需要「USB 调试（安全设置）」并重启手机。
安装时留意手机上的确认弹窗。

### `adb devices` 显示不出设备
- 确认开启了 USB 调试
- Windows 可能需要手机厂商 USB 驱动（Google 手机装 Google USB Driver）
- 部分线只能充电；换线
- 如果电脑上装了手机助手/模拟器，它们可能抢占了 adb；关掉再试

### 读不到正在播放的音乐
1. 先确认 Windows 自己能看到：按音量键，看弹出面板上方有没有媒体卡片
2. 没有的话，播放器没有接入系统媒体控件，PulseDeck 无法读取
3. 有的话，重启 `start.bat`，或在 App 里等待几秒
4. 歌词页显示「没有找到」时，点「重新匹配」；仍不行通常是 LRCLIB 没有这首歌

### 歌词和声音不同步
用歌词页底部的 `−0.3s / +0.3s` 调整，设置会保存在手机上。

### 端口被占用
默认端口 `18765`。如果启动窗口提示端口被占用，先关闭占用该端口的程序，或确认是否已经有一个 PulseDeck 在运行。
重复双击 `start.bat` 会检测到已有实例，不会重复启动。

### 手机息屏后数据不刷新
App 使用 `FLAG_KEEP_SCREEN_ON`，在前台时会保持屏幕常亮；如果按了电源键/回到桌面，系统会暂停 WebView，
回到 App 后会自动重连。

---

## 隐私与安全

- 电脑端仅绑定 `127.0.0.1`，**不接受局域网连接**；手机通过 USB 的 `adb reverse` 访问。
- 除 LRCLIB 歌词请求外，不向任何服务器发送内容；没有账号、没有遥测。
- 频谱通过 Windows 音频回环在本机计算，只发送 32 个归一化数值给手机，不保存、不上传原始音频。
- 电脑截屏只在点按时发生，图片经 USB 回到手机，并保存在电脑 `data\screens\`；不会自动截屏或上传。
为了显示网络延迟，电脑会向 `223.5.5.5` / `1.1.1.1` 的 443 端口发起 TCP 握手（不发送任何内容），无法连接时显示 `--`。
- 剪贴板、文件、进程名等数据只在本机与手机之间传输。
- 手机只能通过 USB 访问；但电脑本机上的任何程序/浏览器也能访问 `127.0.0.1:18765`。当前版本没有账号或令牌认证，请只在个人电脑上运行。
- 本项目未实现 PhoneBox 那样的 TLS 证书固定和 Wi-Fi 配对；请只在可信电脑上开启 USB 调试。
- Android 调试版 APK 使用项目自带 debug 签名，适合个人侧载，不适合上架应用商店。

---

## 从源码构建

环境：JDK 17、Android SDK Platform 35、Build-Tools 35、Gradle 8.9。

```powershell
$env:JAVA_HOME="C:\AndroidDev\jdk17"
$env:ANDROID_HOME="C:\AndroidDev\sdk"
$env:GRADLE_USER_HOME="C:\AndroidDev\gradle-home"
C:\AndroidDev\gradle-8.9\bin\gradle.bat -p "D:\DEEPSEEK001\apps\PulseDeck\app" assembleDebug
```

产物：`app\app\build\outputs\apk\debug\app-debug.apk`。
把产物复制为根目录 `PulseDeck.apk` 后，`install.bat` 即可安装。

电脑端可直接运行：

```powershell
python pc\server.py            # 实时模式，自动检测 USB
python pc\server.py --demo --no-adb --preview   # 演示模式
python pc\server.py --no-adb   # 不操作 ADB，仅本机浏览器预览
```

---

## 和 PhoneBox 的关系

PulseDeck 没有复制 PhoneBox 的代码，但明确借鉴了它的产品思路：

- **本地 Agent 负责一切**，手机只是显示/控制端
- **USB 优先**，用 `adb reverse` 打通，不依赖局域网
- 手机端全屏、常亮、深色仪表盘
- 开箱即用的安装脚本和连接诊断
- 不要求登录、不上传云端

PhoneBox 是一个功能非常完整的项目（155 个小组件、可视化编辑器、AI 会话、天气、自动化、Wi-Fi/Tailscale、TLS 固定等）；
PulseDeck 则是围绕「电脑参数 + 同步歌词 + 轻遥控」做的精简版。需要更强大的面板能力，请支持
[PhoneBox](https://github.com/ersinkoc/phonebox)。

---

## 致谢

- [PhoneBox](https://github.com/ersinkoc/phonebox)（MIT）— USB 面板产品思路与灵感
- [LRCLIB](https://lrclib.net) — 开放歌词 API
- [psutil](https://github.com/giampaolo/psutil)、[winsdk](https://pypi.org/project/winsdk/)、[pycaw](https://github.com/AndreMiras/pycaw) — Windows 系统能力
- Android SDK Platform-Tools（`pc\adb\`）— USB 连接
- 图标、演示封面与演示歌词均为本项目原创

---

## 已知限制
- 内存清理只整理工作集，不会强制结束进程；清理效果取决于当前内存压力
- 部分播放器会接受进度跳转请求但实际不移动
- 频谱依赖默认输出设备的 Windows 音频回环；独占音频模式或某些虚拟声卡可能没有数据，此时频谱保持低平
- 电脑截屏在锁屏、显示器休眠或 UAC 安全桌面时可能只截到黑屏；解锁并点亮屏幕后再试
- 不支持一根 USB 线直接连接两台手机/平板（需要 USB Host/OTG，普通 App 无法稳定实现）

- 只支持 Windows，暂不支持 macOS / Linux
- 只支持 USB，不支持 Wi-Fi / 多电脑切换
- 没有可视化小组件编辑器；界面是固定布局
- GPU 仅对 NVIDIA 做详细读取（`nvidia-smi`）；AMD/Intel 只显示基础信息或为空
- CPU 温度需要额外工具（如 LibreHardwareMonitor），本项目未接入
- 标准版首次安装需要 Python 3.11 – 3.12；便携版已内置运行时，不需要安装 Python
- 歌词版权归原作者所有，本项目只做个人学习用途的歌词展示

---

**祝你用得开心。**  
如果手机屏幕能让你少看几次电脑，这个项目就值了。
