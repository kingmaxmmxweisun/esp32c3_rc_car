# ESP32-C3 恢复出厂设置指南

## 🔄 恢复出厂设置方法

ESP32-C3 恢复出厂设置主要有以下几种方法：

---

## 方法一：擦除Flash（完全清除）

### 使用 esptool.py（推荐）

这是最彻底的方法，会清除所有数据和固件。

#### 1. 安装 esptool

```bash
pip install esptool
```

#### 2. 查找串口

**macOS/Linux:**
```bash
ls /dev/tty.* | grep -i usb
# 或
ls /dev/tty.* | grep -i serial
```

**Windows:**
查看设备管理器中的端口（COM和LPT）

#### 3. 擦除Flash

**macOS/Linux:**
```bash
esptool.py --chip esp32c3 --port /dev/tty.usbserial-1410 erase_flash
```

**Windows:**
```bash
esptool.py --chip esp32c3 --port COM3 erase_flash
```

#### 4. 重新刷入MicroPython固件（可选）

擦除后，如果需要MicroPython，需要重新刷入：

```bash
# 下载最新固件（从 https://micropython.org/download/esp32c3/）
# 然后刷入：
esptool.py --chip esp32c3 --port /dev/tty.usbserial-1410 \
  write_flash -z 0x0 esp32c3-20240105-v1.22.0.bin
```

---

## 方法二：使用 Thonny IDE

### 清除所有文件

1. **打开Thonny**
2. **连接ESP32-C3**
3. **打开文件管理器**：点击 **查看** → **文件**
4. **删除所有文件**：
   - 在左侧 **MicroPython设备** 中
   - 右键点击每个文件 → **删除**
   - 删除 `main.py`、`motor_controller.py`、`servo_controller.py` 等

### 清除boot.py（可选）

如果修改了 `boot.py`，可以删除它，系统会重新创建默认的：

```python
# 在Thonny Shell中执行：
import os
os.remove('boot.py')
# 重启后会自动创建新的boot.py
```

---

## 方法三：使用 mpremote

### 清除所有文件

```bash
# 列出所有文件
mpremote connect /dev/tty.usbserial-1410 ls

# 删除文件
mpremote connect /dev/tty.usbserial-1410 rm main.py
mpremote connect /dev/tty.usbserial-1410 rm motor_controller.py
mpremote connect /dev/tty.usbserial-1410 rm servo_controller.py

# 或删除所有.py文件（除了boot.py）
mpremote connect /dev/tty.usbserial-1410 exec "import os; [os.remove(f) for f in os.listdir() if f.endswith('.py') and f != 'boot.py']"
```

---

## 方法四：使用 ampy

### 删除文件

```bash
# 列出文件
ampy --port /dev/tty.usbserial-1410 ls

# 删除文件
ampy --port /dev/tty.usbserial-1410 rm main.py
ampy --port /dev/tty.usbserial-1410 rm motor_controller.py
ampy --port /dev/tty.usbserial-1410 rm servo_controller.py
```

---

## 方法五：在MicroPython中手动清除

### 通过REPL清除

1. **连接串口**（使用Thonny、PuTTY、screen等）
2. **进入REPL**
3. **执行以下命令**：

```python
import os

# 查看所有文件
print(os.listdir())

# 删除文件
os.remove('main.py')
os.remove('motor_controller.py')
os.remove('servo_controller.py')

# 如果需要，删除boot.py（重启后会重新创建）
# os.remove('boot.py')

# 验证删除
print(os.listdir())
```

---

## 方法六：完全重置（擦除Flash + 重新刷固件）

### 完整步骤

1. **擦除Flash**
   ```bash
   esptool.py --chip esp32c3 --port /dev/tty.usbserial-1410 erase_flash
   ```

2. **下载MicroPython固件**
   - 访问：https://micropython.org/download/esp32c3/
   - 下载最新稳定版本（如 `esp32c3-20240105-v1.22.0.bin`）

3. **刷入固件**
   ```bash
   esptool.py --chip esp32c3 --port /dev/tty.usbserial-1410 \
     write_flash -z 0x0 esp32c3-20240105-v1.22.0.bin
   ```

4. **验证**
   - 连接串口，应该看到MicroPython提示符：
   ```
   MicroPython v1.22.0 on 2024-01-05; ESP32C3 module
   Type "help()" for more information.
   >>>
   ```

---

## 🔧 不同场景的恢复方法

### 场景1：只想删除用户文件，保留MicroPython

**使用Thonny或REPL删除文件**（方法二或方法五）

### 场景2：完全恢复，包括固件

**使用esptool擦除Flash并重新刷固件**（方法一或方法六）

### 场景3：快速清除，准备重新上传代码

**使用mpremote或ampy删除文件**（方法三或方法四）

---

## ⚠️ 注意事项

### 擦除Flash前

- ✅ **备份重要数据**（如果有）
- ✅ **记录当前固件版本**（如果需要）
- ✅ **确认串口正确**

### 擦除Flash后

- ⚠️ **所有文件都会被删除**
- ⚠️ **需要重新刷入MicroPython固件**（如果使用esptool擦除）
- ⚠️ **需要重新上传代码**

### 常见问题

**Q: 擦除后无法连接？**
A: 需要重新刷入MicroPython固件

**Q: 删除boot.py会怎样？**
A: 重启后会自动创建新的默认boot.py

**Q: 如何确认已清除？**
A: 在REPL中执行 `import os; os.listdir()`，应该只看到 `boot.py`（或为空）

---

## 📋 快速恢复检查清单

### 仅清除文件
- [ ] 连接ESP32-C3
- [ ] 打开Thonny或串口工具
- [ ] 删除所有用户文件（main.py等）
- [ ] 验证删除成功
- [ ] 重启设备

### 完全恢复
- [ ] 安装esptool
- [ ] 查找串口
- [ ] 擦除Flash
- [ ] 下载MicroPython固件
- [ ] 刷入固件
- [ ] 验证固件运行
- [ ] 重新上传代码（如需要）

---

## 🚀 恢复后重新部署

恢复出厂设置后，如果需要重新部署RC Car代码：

1. **参考 [DEPLOYMENT.md](DEPLOYMENT.md)** 了解部署方法
2. **参考 [THONNY_GUIDE.md](THONNY_GUIDE.md)** 使用Thonny上传文件
3. **上传三个文件**：
   - `motor_controller.py`
   - `servo_controller.py`
   - `main.py`

---

## 💡 推荐流程

### 快速恢复（保留固件）
```
1. 打开Thonny
2. 连接ESP32-C3
3. 删除所有用户文件
4. 完成！
```

### 完全恢复（重新开始）
```
1. esptool erase_flash
2. 下载最新MicroPython固件
3. esptool write_flash
4. 验证固件
5. 重新上传代码
```

---

恢复完成后，ESP32-C3就回到了初始状态，可以重新开始配置和上传代码了！

