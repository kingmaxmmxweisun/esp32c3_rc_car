# ESP32-C3 引脚映射说明

## 📌 根据您的开发板引脚图

根据您提供的ESP32-C3开发板引脚图，实际可用的GPIO引脚如下：

### 左侧引脚（从上到下）
- **GPIO5** ✅ (可用 - 当前用于舵机)
- GPIO6 ✅ (可用)
- GPIO7 ✅ (可用)
- GPIO8 ✅ (可用)
- GPIO9 ✅ (可用)
- GPIO10 ✅ (可用)
- GPIO20 ✅ (可用)
- GPIO21 ✅ (可用)

### 右侧引脚（从上到下，除电源外）
- GPIO4 ✅ (可用)
- GPIO3 ✅ (可用)
- GPIO2 ✅ (可用)
- GPIO1 ✅ (可用)
- GPIO0 ✅ (可用，但注意：Boot按钮，启动时拉低进入下载模式)

### 电源引脚
- **5V** - 5V电源输出
- **GND** - 地
- **3V3** - 3.3V电源输出

---

## ⚠️ 当前代码问题

**当前代码配置：**
- GPIO14 → 电机控制1 (ULN2003 IN1) ❌ **此引脚不存在！**
- GPIO15 → 电机控制2 (ULN2003 IN2) ❌ **此引脚不存在！**
- GPIO5 → 舵机控制 ✅ **正确**

---

## ✅ 推荐的引脚配置

### 方案1：使用GPIO6和GPIO7（推荐）

```python
# 电机控制
GPIO6 → ULN2003驱动板 IN1
GPIO7 → ULN2003驱动板 IN2

# 舵机控制
GPIO5 → 舵机信号线 ✅ (保持不变)
```

**优点：**
- GPIO6和GPIO7相邻，方便接线
- 不是特殊功能引脚
- 支持PWM

### 方案2：使用GPIO8和GPIO9

```python
# 电机控制
GPIO8 → ULN2003驱动板 IN1
GPIO9 → ULN2003驱动板 IN2

# 舵机控制
GPIO5 → 舵机信号线 ✅ (保持不变)
```

### 方案3：使用GPIO10和GPIO20

```python
# 电机控制
GPIO10 → ULN2003驱动板 IN1
GPIO20 → ULN2003驱动板 IN2

# 舵机控制
GPIO5 → 舵机信号线 ✅ (保持不变)
```

---

## 🔧 如何修改代码

### 修改 main.py

将第22行的引脚配置改为：

**方案1（推荐）：**
```python
self.motor = MotorController(pin1=6, pin2=7)
```

**或方案2：**
```python
self.motor = MotorController(pin1=8, pin2=9)
```

**或方案3：**
```python
self.motor = MotorController(pin1=10, pin2=20)
```

### 修改 motor_controller.py（如果需要）

如果默认值也需要修改，编辑 `motor_controller.py` 第13行：

```python
def __init__(self, pin1=6, pin2=7, pwm_freq=1000):  # 改为实际引脚
```

---

## 📋 引脚功能说明

### GPIO0
- ⚠️ **注意**：Boot引脚，启动时拉低进入下载模式
- 可用作普通GPIO，但建议避免使用

### GPIO1
- ADC1-0，可用作模拟输入或GPIO

### GPIO2
- A0，可用作模拟输入或GPIO

### GPIO3
- A1，可用作模拟输入或GPIO

### GPIO4
- A2，可用作模拟输入或GPIO

### GPIO5
- A3，当前用于舵机控制 ✅

### GPIO6
- SDA，I2C数据线，也可用作GPIO ✅ **推荐用于电机**

### GPIO7
- SCL，I2C时钟线，也可用作GPIO ✅ **推荐用于电机**

### GPIO8
- SCK，SPI时钟，也可用作GPIO ✅

### GPIO9
- MISO，SPI主入从出，也可用作GPIO ✅

### GPIO10
- MOSI，SPI主出从入，也可用作GPIO ✅

### GPIO20
- RX，UART接收，也可用作GPIO ✅

### GPIO21
- TX，UART发送，也可用作GPIO ✅

---

## 🎯 最终推荐配置

**电机控制：**
- GPIO6 → ULN2003驱动板 IN1
- GPIO7 → ULN2003驱动板 IN2

**舵机控制：**
- GPIO5 → 舵机信号线（保持不变）

**电源：**
- 5V引脚 → 可用于舵机VCC（如果电流足够）
- 3V3引脚 → ESP32-C3工作电压
- GND → 所有设备共地

---

## 📝 修改步骤

1. **修改 main.py**
   ```python
   # 第22行，改为：
   self.motor = MotorController(pin1=6, pin2=7)
   ```

2. **重新上传代码**
   - 使用Thonny上传修改后的 `main.py`

3. **更新硬件接线**
   - ESP32-C3 GPIO6 → ULN2003驱动板 IN1
   - ESP32-C3 GPIO7 → ULN2003驱动板 IN2
   - ESP32-C3 GPIO5 → 舵机信号线（不变）

---

## ⚠️ 注意事项

1. **GPIO6和GPIO7是I2C引脚**
   - 如果将来需要使用I2C（如OLED显示屏），需要选择其他引脚
   - 当前不使用I2C，可以安全使用

2. **GPIO0是Boot引脚**
   - 建议避免使用，除非必要

3. **电源引脚**
   - 5V引脚：如果板载稳压器支持，可以用于舵机
   - 3V3引脚：ESP32-C3工作电压
   - GND：必须共地

4. **PWM支持**
   - 所有GPIO都支持PWM，可以正常使用

---

修改完成后，代码就能在您的开发板上正常工作了！

