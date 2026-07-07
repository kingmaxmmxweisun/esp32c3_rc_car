# Thonny IDE 使用指南 - 完整步骤

## ✅ 是的，需要上传所有三个文件！

您的RC Car项目需要以下三个文件，**都必须上传**到ESP32-C3：

1. ✅ `main.py` - 主控制程序
2. ✅ `motor_controller.py` - 电机控制器
3. ✅ `servo_controller.py` - 舵机控制器

**原因：** `main.py` 会导入另外两个模块，如果缺少任何一个文件，程序会报错 `ImportError`。

---

## 📋 详细上传步骤

### 第一步：准备Thonny IDE

1. **下载并安装 Thonny**
   - 访问 [thonny.org](https://thonny.org)
   - 下载适合您系统的版本（Windows/macOS/Linux）
   - 安装并打开Thonny

2. **配置MicroPython解释器**
   - 点击顶部菜单：**运行** → **选择解释器**
   - 选择 **MicroPython (ESP32)**
   - 在端口下拉菜单中选择您的ESP32-C3串口
     - macOS/Linux: 通常是 `/dev/tty.usbserial-xxx` 或 `/dev/cu.usbserial-xxx`
     - Windows: 通常是 `COM3`、`COM4` 等
   - 点击 **确定**

3. **首次使用需要刷固件**
   - 如果ESP32-C3还没有MicroPython固件，点击 **工具** → **选项** → **解释器**
   - 点击 **安装或更新 MicroPython**
   - 选择芯片类型：**ESP32-C3**
   - 选择最新稳定版本
   - 点击 **安装**

### 第二步：连接ESP32-C3

1. 用USB线将ESP32-C3连接到电脑
2. 在Thonny右下角应该能看到 "MicroPython (ESP32)" 和串口信息
3. 如果连接成功，下方Shell窗口会显示：
   ```
   MicroPython v1.22.0 on 2024-01-05; ESP32C3 module
   >>> 
   ```

### 第三步：上传文件（三种方法）

#### 方法A：逐个文件上传（推荐新手）

1. **上传 motor_controller.py**
   - 在Thonny中打开 `motor_controller.py` 文件
   - 点击菜单：**文件** → **另存为...**
   - 在弹出的对话框中，选择 **MicroPython设备**（不是"此电脑"）
   - 保持文件名为 `motor_controller.py`
   - 点击 **保存**
   - ✅ 看到 "文件已保存" 提示

2. **上传 servo_controller.py**
   - 在Thonny中打开 `servo_controller.py` 文件
   - 点击菜单：**文件** → **另存为...**
   - 选择 **MicroPython设备**
   - 保持文件名为 `servo_controller.py`
   - 点击 **保存**
   - ✅ 看到 "文件已保存" 提示

3. **上传 main.py**
   - 在Thonny中打开 `main.py` 文件
   - 点击菜单：**文件** → **另存为...**
   - 选择 **MicroPython设备**
   - 保持文件名为 `main.py`
   - 点击 **保存**
   - ✅ 看到 "文件已保存" 提示

#### 方法B：使用文件管理器（批量上传）

1. 在Thonny中，点击 **查看** → **文件**
2. 左侧会显示两个文件管理器：
   - **此电脑**（本地文件）
   - **MicroPython设备**（ESP32-C3上的文件）

3. **上传文件**：
   - 在 **此电脑** 中找到您的三个 `.py` 文件
   - 逐个拖拽或右键复制到 **MicroPython设备**
   - 或者：右键点击文件 → **上传到** → **MicroPython设备**

4. **验证上传**：
   - 在 **MicroPython设备** 中应该能看到三个文件：
     - `boot.py`（系统文件）
     - `main.py` ✅
     - `motor_controller.py` ✅
     - `servo_controller.py` ✅

#### 方法C：使用Shell命令（高级）

在Thonny的Shell窗口中，您可以手动上传：

```python
# 注意：这个方法需要先手动复制文件内容
# 1. 打开 motor_controller.py，复制全部内容
# 2. 在Shell中输入以下命令创建文件：
f = open('motor_controller.py', 'w')
# 3. 粘贴内容到编辑器中，然后执行
# ... （不推荐，比较繁琐）
```

**推荐使用方法A或方法B。**

---

## ✅ 验证文件上传成功

### 方法1：查看文件列表

在Thonny Shell中输入：
```python
>>> import os
>>> os.listdir()
['boot.py', 'main.py', 'motor_controller.py', 'servo_controller.py']
```

如果看到所有三个文件，说明上传成功！✅

### 方法2：测试导入

在Shell中输入：
```python
>>> from motor_controller import MotorController
>>> from servo_controller import ServoController
>>> from main import RCCar
```

如果没有报错，说明文件都上传正确！✅

### 方法3：查看文件管理器

在Thonny左侧的 **MicroPython设备** 文件管理器中，应该能看到三个文件。

---

## 🚀 运行程序

### 方法1：在Thonny中运行

1. 在Thonny中打开 `main.py`（确保打开的是设备上的文件）
2. 点击顶部工具栏的 **运行** 按钮（绿色三角形）
   - 或按快捷键 `F5`
3. 程序会在Shell窗口中运行，您可以看到输出信息

### 方法2：自动运行（重启设备）

如果文件名为 `main.py`，ESP32-C3重启后会自动运行这个文件。

**重启设备**：
- 在Shell中输入：`import machine; machine.reset()`
- 或者按ESP32-C3板上的复位按钮

---

## ❓ 常见问题

### Q1: 上传顺序重要吗？

**A:** 不重要！您可以按任意顺序上传三个文件。但建议先上传被导入的文件（`motor_controller.py` 和 `servo_controller.py`），最后上传 `main.py`。

### Q2: 如果只上传 main.py 会怎样？

**A:** 程序会报错：
```
ImportError: no module named 'motor_controller'
```
或
```
ImportError: no module named 'servo_controller'
```

### Q3: 需要上传 boot.py 吗？

**A:** 不需要。`boot.py` 是MicroPython系统的启动文件，已经存在于设备上。如果设备上没有 `boot.py`，系统会自动创建。

### Q4: 文件上传后保存在哪里？

**A:** 保存在ESP32-C3的flash文件系统中。即使断电重启，文件仍然存在。

### Q5: 如何更新文件？

**A:** 直接重新上传同名文件即可，会覆盖旧文件。

### Q6: 如何删除文件？

**A:** 在Thonny的文件管理器中，右键点击文件 → **删除**

或在Shell中：
```python
>>> import os
>>> os.remove('文件名.py')
```

### Q7: 上传文件后找不到？

**A:** 
- 检查是否选择了正确的设备（MicroPython设备）
- 刷新文件管理器视图
- 在Shell中输入 `os.listdir()` 查看文件列表

### Q8: 程序运行后如何停止？

**A:** 
- 按 `Ctrl+C` 停止程序
- 在Thonny中点击红色的停止按钮

---

## 📝 完整操作流程总结

```
1. 打开Thonny
2. 配置解释器（MicroPython ESP32，选择串口）
3. 连接ESP32-C3
4. 上传 motor_controller.py
5. 上传 servo_controller.py
6. 上传 main.py
7. 验证文件（os.listdir()）
8. 运行程序（F5）
```

---

## 💡 小贴士

1. **建议先上传被导入的模块**（motor_controller.py 和 servo_controller.py），再上传 main.py

2. **使用文件管理器更方便** - 可以同时看到本地和设备上的文件，方便管理

3. **保持文件打开** - 上传后可以继续在Thonny中编辑，方便调试

4. **查看输出** - Shell窗口会显示所有 `print()` 输出，方便调试

5. **快速测试** - 上传单个文件后，可以在Shell中快速测试：
   ```python
   >>> from motor_controller import MotorController
   >>> motor = MotorController()
   ```

---

## 🎯 上传成功标志

当您看到以下情况时，说明上传成功：

✅ Thonny文件管理器中显示三个文件
✅ Shell中 `os.listdir()` 列出三个文件
✅ 可以成功导入模块：`from motor_controller import MotorController`
✅ 程序可以正常运行

现在您可以开始控制RC Car了！🚗

