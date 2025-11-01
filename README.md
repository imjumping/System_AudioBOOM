# Imjumping System_Audioboom

一个实时监测系统音频响度的工具，包含 Scratch 扩展和 Python 后端服务。

## 功能特点

- 🎵 实时监测系统默认音频输出设备的响度
- 🚀 低延迟响应，适合实时交互应用
- 🌐 提供 HTTP API 接口
- 🧩 支持 Scratch 编程集成
- ⚡ 轻量级设计，资源占用低

## 要求

- Linux（使用 PulseAudio）
- Turbowarp

## 安装依赖

```bash
# 安装系统依赖(debian)
sudo apt update
sudo apt install pulseaudio-utils

pip install numpy
```

## 使用方法

### 1. 启动后端服务

```bash
python main.py
```

服务启动后会在 `http://localhost:11451` 提供 API 接口。

### 2. 在 Scratch 中使用

将 `Scratch.js` 文件中的扩展代码添加到 Scratch 项目中：

```javascript
// 在 Scratch 扩展管理器中添加此代码
class AudioLoudnessExtension {
    // ... 扩展代码
}
```

或者直接加载 `Scratch.js` 文件。

### 3. Scratch 积木块

扩展提供两个积木块：

- **响度值**：返回当前音频响度数值（0-100+）
- **响度超过[THRESHOLD]?**：判断响度是否超过指定阈值，返回布尔值

## API 接口

### GET / 

获取当前响度数据

**响应示例：**
```json
{
    "loudness": 114514.1919810,
    "timestamp": 114514.1919810
}
```

## 技术细节

### 音频采集
- 使用 `parec` 命令捕获系统音频
- 采样率：48000 Hz
- 格式：32位浮点数，立体声
- 缓冲区大小：64样本

### 响度计算
- 实时计算音频数据的平均绝对值
- 双声道混合处理
- 数值范围：0（静音）到 100+（最大音量）

### 性能优化
- 多线程处理（采集、计算、HTTP服务）
- 小缓冲区设计降低延迟
- 非阻塞队列避免积压

## 项目结构

```
.
├── main.py              # Python 后端服务主程序
├── Scratch.js           # Scratch 扩展代码
├── README.md           # 项目说明文档
└── LICENSE             # 许可证文件
```

## 故障排除

### 常见问题

1. **无法找到音频设备**
   - 检查 PulseAudio 是否运行：`pulseaudio --check`
   - 确认默认音频输出设备：`pactl get-default-sink`

2. **权限问题**
   - 确保有权限访问音频设备
   - 可能需要添加到 `audio` 用户组

3. **端口占用**
   - 确保 11451 端口未被其他程序占用

4. **CORS 跨域问题**
   - 后端服务已设置 CORS 头部，支持跨域访问
   - 确保在支持扩展的 Scratch 版本（如 Turbowarp）中使用

### 调试模式

如需查看详细日志，可以修改 Python 代码中的错误输出设置。

## 应用场景

- 📊 实时音频监控
- 🎵 音乐互动应用
- 🔔 声音触发事件
- 🎮 语音控制游戏

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目！

---

**(这个readme其实是AI写的🤪)**