# FunASR SRT 字幕生成

基于 [FunASR](https://github.com/modelscope/FunASR) 的本地语音识别 Web 应用，上传音频自动生成按说话人分离的 SRT 字幕文件。

## 项目结构

```
funasr-project/
├── funasr_env/       # Python 虚拟环境
├── funasr_web.py     # 主程序（Gradio Web UI）
├── start.sh          # 一键启动脚本
└── README.md         # 本文件
```

## 环境

| 组件 | 版本/说明 |
|------|-----------|
| Python | 3.14.3（Homebrew） |
| PyTorch | 2.12.0 |
| FunASR | 1.3.9 |
| Gradio | 6.16.0 |
| 设备 | Apple M1 (arm64)，MPS 加速 |
| 操作系统 | macOS |

## 功能

- 上传音频文件，自动语音识别
- VAD 语音活动检测，自动分段
- CAM++ 说话人分离，按人声标记
- 标点自动恢复（Paraformer 模式）
- 一键导出 SRT 字幕文件
- 双模型可选切换

## 模型选择

| 模型 | 语言 | CER | 速度 (CPU) | 特点 |
|------|------|-----|------------|------|
| Paraformer-Large | 中/英 | 9.30% | 15.6x | 原生日志戳，需外部标点 |
| SenseVoice-Small | 50+ | 5.14% | 17.2x | 自带标点/情感，VAD 分段时间轴 |

默认使用 Paraformer-Large，页面可通过单选按钮切换。

## 启动

```bash
# 方式一：脚本启动（推荐）
/Users/lei/Documents/proj/funasr-project/start.sh

# 方式二：手动启动
source /Users/lei/Documents/proj/funasr-project/funasr_env/bin/activate
python3 /Users/lei/Documents/proj/funasr-project/funasr_web.py
```

启动后访问 `http://localhost:7860`，终端 `Ctrl+C` 退出。

## 依赖安装

```bash
# 创建虚拟环境
python3 -m venv funasr_env

# 激活
source funasr_env/bin/activate

# 安装 PyTorch（Apple Silicon）
pip install torch torchaudio

# 安装 FunASR 及 Web 依赖
pip install funasr gradio fastapi uvicorn python-multipart
```

## 模型缓存

模型首次加载时自动从 ModelScope 下载，缓存于 `~/.cache/modelscope/hub/`，后续启动直接使用缓存。

## 已知问题

- macOS 代理软件（Clash/V2Ray 等）会干扰 Gradio 启动，`start.sh` 已自动清除代理环境变量
- 启动需约 30 秒（加载 4 个模型到内存）
- SenseVoice 输出含特殊标记（`<|zh|>` 等），已自动过滤
