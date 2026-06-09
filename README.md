# PhoneBot — 手机屏幕物理操作机器人

通过物理触手远程操控手机屏幕，纯硬件层面交互，无需在手机上安装任何软件。

## 文件结构

```
PhoneBot/
├── phonebot-design.md      # 完整方案设计文档
├── doc/
│   └── assembly-guide.md   # 详细组装指南
├── openscad/               # 3D打印零件 (OpenSCAD源文件)
│   ├── 01_base_plate.scad  # 底板框架
│   ├── 02_x_carriage.scad  # X轴滑块 + 舵机支架
│   ├── 03_y_carriage.scad  # Y轴滑块 (×2)
│   ├── 04_phone_clamp.scad # 手机夹具 (×2)
│   ├── 05_camera_mount.scad# 摄像头支架
│   └── 06_pen_holder.scad  # 笔夹
├── phonebot/               # Python 控制程序
│   ├── app.py              # Flask Web 服务 (主入口)
│   ├── camera.py           # USB摄像头 MJPEG推流
│   ├── motion.py           # CoreXY步进电机 + Z舵机控制
│   ├── calibrate.py        # 坐标标定工具
│   ├── config.py           # 配置文件 (GPIO引脚/参数)
│   ├── requirements.txt    # Python 依赖
│   ├── install.sh          # 一键安装脚本
│   ├── phonebot.service    # systemd 开机自启
│   ├── templates/
│   │   └── index.html      # Web 控制面板
│   └── .gitignore
```

## 快速开始

### 硬件清单

约 ¥350-450，详见 `phonebot-design.md` 第5节。

### 组装

详见 `doc/assembly-guide.md`。

### 软件

```bash
# 树莓派上执行
cd ~/phonebot
chmod +x install.sh
./install.sh

# 启动
source venv/bin/activate
python app.py
```

### 远程访问

浏览器打开 `http://<树莓派ZeroTier IP>:5000`，点击画面即可操控手机。

## 支持操作

- **点击** — 点击视频画面 = 点击手机屏幕
- **滑动** — 切换到滑动模式，设起点和终点
- **长按** — 切换到长按模式，点击位置长按0.8秒
- **移动** — 移动触手到指定位置（不按压）

## 技术栈

| 组件 | 技术 |
|------|------|
| 控制器 | Raspberry Pi Zero 2W |
| 电机 | 28BYJ-48 + ULN2003 × 2 |
| 舵机 | SG90 × 1 |
| 摄像头 | USB 1080p |
| 后端 | Python + Flask + OpenCV + RPi.GPIO |
| 前端 | HTML + JavaScript (原生) |
| 内网穿透 | ZeroTier |
| 机械结构 | CoreXY 皮带驱动 |

> **STL 文件说明**: `stl/` 目录包含 Python 脚本生成的简化 STL 模型（可直接切片打印）。如需精确模型，请安装 [OpenSCAD](https://openscad.org/) 后从 `openscad/*.scad` 文件导出。
> 
> 生成命令: `python3 openscad/generate_stl.py`
