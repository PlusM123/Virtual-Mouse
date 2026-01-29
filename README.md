# Gesture-Flip

本项目是2025秋季学期Python课程的期末项目。
Gesture-Flip 是一个基于手势识别的非接触式控制系统。通过摄像头捕捉用户手势，实现对电脑的翻页和滚动操作，解放你的双手。

## ✨ 功能特性

- **非接触式控制**：利用摄像头实时捕捉手势，无需物理接触设备。
- **多种控制模式**：
  - **翻页模式 (Horizontal)**：识别点赞手势模拟键盘 `Page Down` 按键，适合阅读电子书或 PPT 演示。
  - **滚动模式 (Vertical)**：根据手掌位置移动实现页面的连续滚动，适合浏览网页。
- **跨平台支持**：基于 Web 技术的前端界面和 Python 后端，易于部署。

## 🛠 技术栈

- **后端**：Python, FastAPI, OpenCV, MediaPipe, PyAutoGUI
- **前端**：Vue 3, TypeScript, Vite

## 🚀 快速开始

### 1. 环境准备

- Python 3.8+
- Node.js 18+
- 摄像头设备

### 2. 启动后端服务

进入 `backend` 目录，安装依赖并启动服务：

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

后端服务默认运行在 `http://0.0.0.0:8000`。

### 3. 启动前端界面

进入 `frontend` 目录，安装依赖并启动开发服务器：

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务
npm run dev
```

打开浏览器访问前端控制台（通常是 `http://localhost:5173`）。

## 📖 使用说明

1. 确保后端服务已启动且摄像头权限已授予。
2. 打开前端页面，你应该能看到摄像头的实时预览。
3. **翻页模式 (Horizontal)**：
   - 设置为“左右翻页”模式。
   - **竖起大拇指 (Thumbs Up)**：触发向下翻页 (`Page Down`)。
4. **滚动模式 (Vertical)**：
   - 设置为“上下滑动”模式。
   - 上下移动手掌控制页面滚动。

## ⚠️ 注意事项

- 请确保光线充足，以便摄像头能准确识别手势。
- 手势识别依赖 MediaPipe，初次运行时可能需要下载模型文件。
- 模拟按键功能依赖 `PyAutoGUI`，在某些操作系统上可能需要授予辅助功能权限。