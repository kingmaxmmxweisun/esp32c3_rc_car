# ESP32-C3 代码部署指南

## 📌 前提条件

1. **ESP32-C3 开发板**
2. **USB数据线**（支持数据传输）
3. **已安装Python**（推荐Python 3.7+）
4. **串口驱动**（CH340/CP2102等，根据您的开发板）

## 🔧 方法一：使用 Thonny IDE（推荐新手）

Thonny 是最简单的MicroPython开发工具，适合初学者。

### 1. 安装 Thonny

- **macOS**: 从官网下载或使用 Homebrew:
  ```bash
  brew install --cask thonny
  ```
- **Windows**: 从 [thonny.org](https://thonny.org) 下载安装包
- **Linux**: `sudo apt install thonny` 或从官网下载

### 2. 配置 Thonny

1. 打开 Thonny
2. 点击 **运行** → **选择解释器**
3. 选择 **MicroPython (ESP32)**
4. 选择正确的串口（如 `/dev/tty.usbserial-xxx` 或 `COM3`）
5. 点击 **安装或更新 MicroPython**
   - 选择芯片类型：**ESP32-C3**
   - 选择最新稳定版本
   - 点击 **安装**

### 3. 上传代码

**重要：需要上传所有三个文件！**

1. 连接 ESP32-C3 到电脑
2. 在 Thonny 中打开 `motor_controller.py`
3. 点击 **文件** → **另存为...**
4. 选择 **MicroPython设备**（不是"此电脑"）
5. 保存为 `motor_controller.py`
6. 重复步骤2-5，上传：
   - `servo_controller.py`
   - `main.py`（最后上传）

**或者使用文件管理器**：
- 点击 **查看** → **文件**
- 在左侧文件管理器中，从 **此电脑** 拖拽三个文件到 **MicroPython设备**

**验证上传成功**：
在Shell中输入 `import os; os.listdir()`，应该看到所有三个文件。

**详细步骤请参考：[THONNY_GUIDE.md](THONNY_GUIDE.md)**

### 4. 运行代码

在 Thonny 中直接点击 **运行** 按钮，或按 `F5`

---

## 🔧 方法二：使用 ampy（命令行工具）

ampy 是 Adafruit 提供的 MicroPython 文件管理工具。

### 1. 安装 ampy

```bash
pip install adafruit-ampy
```

### 2. 查看串口

**macOS/Linux:**
```bash
ls /dev/tty.* | grep -i usb
# 或
ls /dev/tty.* | grep -i serial
```

**Windows:**
查看设备管理器中的端口（COM和LPT）

### 3. 上传文件

假设您的串口是 `/dev/tty.usbserial-1410`（请替换为实际串口）：

```bash
# 上传主程序
ampy --port /dev/tty.usbserial-1410 put main.py

# 上传电机控制器
ampy --port /dev/tty.usbserial-1410 put motor_controller.py

# 上传舵机控制器
ampy --port /dev/tty.usbserial-1410 put servo_controller.py
```

**Windows 示例:**
```bash
ampy --port COM3 put main.py
ampy --port COM3 put motor_controller.py
ampy --port COM3 put servo_controller.py
```

### 4. 运行代码

使用 ampy 运行代码：
```bash
ampy --port /dev/tty.usbserial-1410 run main.py
```

或使用串口工具（如 `screen`, `minicom`, `PuTTY`）连接后：
```python
exec(open('main.py').read())
```

---

## 🔧 方法三：使用 rshell（功能更强大）

rshell 提供类似 shell 的文件管理功能。

### 1. 安装 rshell

```bash
pip install rshell
```

### 2. 连接设备

```bash
rshell -p /dev/tty.usbserial-1410
# Windows: rshell -p COM3
```

### 3. 上传文件

在 rshell 中：
```bash
# 复制文件到设备
cp main.py /pyboard/
cp motor_controller.py /pyboard/
cp servo_controller.py /pyboard/

# 退出 rshell
exit
```

### 4. 运行代码

重新连接 rshell 后：
```bash
repl
>>> exec(open('main.py').read())
```

---

## 🔧 方法四：使用 esptool + mpremote（最新推荐）

mpremote 是 MicroPython 官方推荐的新工具。

### 1. 安装 mpremote

```bash
pip install mpremote
```

### 2. 查看设备

```bash
mpremote connect list
```

### 3. 上传文件

```bash
# 上传所有Python文件
mpremote cp main.py :
mpremote cp motor_controller.py :
mpremote cp servo_controller.py :
```

### 4. 运行代码

```bash
mpremote run main.py
```

或进入交互式 REPL：
```bash
mpremote
>>> exec(open('main.py').read())
```

---

## 📝 快速部署脚本

创建一个自动化部署脚本：

### macOS/Linux 部署脚本

创建 `deploy.sh`:

```bash
#!/bin/bash

# 配置您的串口（请修改为实际串口）
PORT="/dev/tty.usbserial-1410"

echo "正在上传文件到 ESP32-C3..."
echo "串口: $PORT"

# 检查 mpremote 是否安装
if command -v mpremote &> /dev/null; then
    echo "使用 mpremote 上传..."
    mpremote connect $PORT cp main.py :
    mpremote connect $PORT cp motor_controller.py :
    mpremote connect $PORT cp servo_controller.py :
    echo "上传完成！"
elif command -v ampy &> /dev/null; then
    echo "使用 ampy 上传..."
    ampy --port $PORT put main.py
    ampy --port $PORT put motor_controller.py
    ampy --port $PORT put servo_controller.py
    echo "上传完成！"
else
    echo "错误: 请先安装 mpremote 或 ampy"
    echo "安装命令: pip install mpremote"
    exit 1
fi
```

使用：
```bash
chmod +x deploy.sh
./deploy.sh
```

### Windows 部署脚本

创建 `deploy.bat`:

```batch
@echo off
set PORT=COM3
echo 正在上传文件到 ESP32-C3...
echo 串口: %PORT%

python -m mpremote connect %PORT% cp main.py :
python -m mpremote connect %PORT% cp motor_controller.py :
python -m mpremote connect %PORT% cp servo_controller.py :

echo 上传完成！
pause
```

---

## 🔍 恢复出厂设置

如果ESP32-C3出现问题或需要完全重置，请参考 **[RESET_GUIDE.md](RESET_GUIDE.md)** 了解如何恢复出厂设置。

---

## 🔍 首次使用：刷入 MicroPython 固件

如果您的 ESP32-C3 还没有 MicroPython，需要先刷入固件：

### 1. 下载 MicroPython 固件

访问 [MicroPython ESP32-C3 下载页面](https://micropython.org/download/esp32c3/)

下载最新的 `.bin` 文件（如 `esp32c3-20240105-v1.22.0.bin`）

### 2. 安装 esptool

```bash
pip install esptool
```

### 3. 擦除并刷入固件

**macOS/Linux:**
```bash
# 擦除flash
esptool.py --chip esp32c3 --port /dev/tty.usbserial-1410 erase_flash

# 刷入固件（替换为实际文件路径）
esptool.py --chip esp32c3 --port /dev/tty.usbserial-1410 \
  write_flash -z 0x0 esp32c3-20240105-v1.22.0.bin
```

**Windows:**
```bash
esptool.py --chip esp32c3 --port COM3 erase_flash
esptool.py --chip esp32c3 --port COM3 write_flash -z 0x0 esp32c3-20240105-v1.22.0.bin
```

### 4. 验证安装

使用串口工具连接（115200波特率），应该看到：
```
MicroPython v1.22.0 on 2024-01-05; ESP32C3 module with ESP32C3
Type "help()" for more information.
>>>
```

---

## ✅ 验证代码已上传

使用串口工具连接ESP32-C3（115200波特率），然后：

```python
>>> import os
>>> os.listdir()
['boot.py', 'main.py', 'motor_controller.py', 'servo_controller.py']
```

如果看到这些文件，说明上传成功！

---

## 🚀 运行代码

### 方法1：重启设备（自动运行）

如果文件名为 `main.py`，ESP32-C3 重启后会自动运行。

### 方法2：手动运行

通过串口 REPL：
```python
>>> exec(open('main.py').read())
```

或使用工具运行：
```bash
# mpremote
mpremote run main.py

# ampy
ampy --port /dev/tty.usbserial-1410 run main.py
```

---

## 🐛 常见问题

### 1. 找不到串口

- 检查USB线是否支持数据传输（有些线只能充电）
- 检查驱动是否安装正确
- 尝试不同的USB端口

### 2. 上传失败

- 确保没有其他程序占用串口（关闭Thonny等）
- 尝试按一下ESP32-C3的复位按钮
- 检查串口权限（Linux/macOS可能需要 `sudo`）

### 3. 导入模块失败

确保所有文件都已上传：
```python
>>> import os
>>> os.listdir()
```

### 4. 代码运行后立即重启

可能是代码有错误，检查串口输出的错误信息。

---

## 📚 推荐工具总结

| 工具 | 适用场景 | 安装命令 |
|------|---------|---------|
| **Thonny** | 新手、可视化操作 | `brew install --cask thonny` |
| **mpremote** | 命令行、官方推荐 | `pip install mpremote` |
| **ampy** | 简单文件上传 | `pip install adafruit-ampy` |
| **rshell** | 高级文件管理 | `pip install rshell` |
| **esptool** | 刷固件 | `pip install esptool` |

---

## 💡 开发建议

1. **开发阶段**：使用 Thonny，方便调试和查看输出
2. **部署阶段**：使用 mpremote 或脚本批量上传
3. **调试**：通过串口监视器查看 `print()` 输出
4. **版本管理**：本地代码用 Git，上传时确保版本一致

