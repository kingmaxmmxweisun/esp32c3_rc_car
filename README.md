# ESP32-C3 Mini RC Car 控制方案

## 📋 硬件清单

| 类型 | 型号/说明 | 数量 |
|------|----------|------|
| 主控 | ESP32-C3 | 1 |
| 电机驱动 | ULN2003（可做电机正反转） | 1 |
| 电机 | 3–6 V 直流两线小电机 | 1（驱动四轮联动轴） |
| 舵机 | 微型 9 g（控制前轮转向） | 1 |
| 电源 | 3–6 V 电池组（AA / LiPo）+ 稳压到 3.3–5 V 供 ESP32 & 舵机 | 1 |
| 其他 | 杜邦线、焊接件、螺丝、轴承等 | 若干 |

## 🔌 硬件接线

### A. DC 马达（通过 ULN2003 正反转）

ULN2003 是 7 路达林顿阵列，可以做 H 桥逻辑（用两个通道控制两极输出）。

**马达两端 A/B 接 ULN2003 驱动板输出：**

```
ESP32-C3 GPIO6  ──> ULN2003驱动板 IN1（根据实际开发板修改）
ESP32-C3 GPIO7  ──> ULN2003驱动板 IN2（根据实际开发板修改）
ULN2003驱动板 OUT1 ──> Motor A
ULN2003驱动板 OUT2 ──> Motor B
ULN2003驱动板 GND ──> 电源地
ULN2003驱动板 VCC ──> 电机电源正极 (5V-12V)
```

**⚠️ 注意：** 根据您的开发板引脚图，GPIO14和GPIO15不存在。代码已更新为GPIO6和GPIO7。如果您的开发板不同，请参考 [PIN_MAPPING.md](PIN_MAPPING.md) 修改引脚配置。

详细接线说明请参考：[WIRING.md](WIRING.md)

**控制逻辑：**

| IN1 | IN2 | 马达状态 |
|-----|-----|---------|
| 1   | 0   | 前进     |
| 0   | 1   | 后退     |
| 0   | 0   | 停止     |
| 1   | 1   | 制动/短路 |

> **注意：** ESP32‑C3 输出 3.3V 可能略低，可直接驱动小电机；若电机电流大，可加 MOSFET 驱动或用外部 5 V 电源。

### B. 舵机（前轮转向）

```
ESP32-C3 GPIO5 ──> 舵机信号
舵机 VCC ──> 5V 电源
舵机 GND ──> 电源地
```

ESP32‑C3 直接 PWM 控制即可。

## 📁 文件说明

- `main.py` - 主控制程序，包含RCCar类和TCP服务器
- `motor_controller.py` - ULN2003电机驱动控制器，支持正反转和PWM调速
- `servo_controller.py` - 舵机控制器，用于控制前轮转向
- `DEPLOYMENT.md` - **详细的代码部署指南**（如何将代码写入ESP32-C3）
- `ARCHITECTURE.md` - **程序架构与模块通讯分析**（系统设计文档）
- `FEATURES.md` - **功能清单与扩展建议**（当前功能和可扩展功能）
- `COMMUNICATION.md` - **通讯方式分析**（通讯协议、数据流、扩展方案）
- `THONNY_GUIDE.md` - **Thonny IDE 详细使用指南**（上传文件完整步骤）
- `WIRING.md` - **硬件接线详细说明**（ULN2003驱动板、舵机、电源接线）
- `RESET_GUIDE.md` - **ESP32-C3 恢复出厂设置指南**（清除文件、重置固件）
- `PIN_MAPPING.md` - **引脚映射说明**（根据实际开发板调整引脚配置）
- `QUICK_REFERENCE.md` - 快速参考指南
- `deploy.sh` - macOS/Linux 一键部署脚本

## 📥 代码部署

**重要：** 请查看 **[DEPLOYMENT.md](DEPLOYMENT.md)** 了解详细的代码上传方法。

### 快速部署（macOS/Linux）

1. 确保已安装部署工具：
   ```bash
   pip install mpremote  # 或 pip install adafruit-ampy
   ```

2. 查找您的串口：
   ```bash
   ls /dev/tty.* | grep -i usb
   ```

3. 运行部署脚本：
   ```bash
   ./deploy.sh /dev/tty.usbserial-1410  # 替换为您的实际串口
   ```

### 手动部署

使用您喜欢的工具（Thonny、mpremote、ampy等）上传以下文件到ESP32-C3：
- `main.py`
- `motor_controller.py`
- `servo_controller.py`

详细说明请参考 `DEPLOYMENT.md`。

## 🚀 使用方法

### 1. 基本使用

```python
from main import RCCar

# 初始化RC Car
car = RCCar()

# 前进
car.forward(speed=50)  # 50%速度

# 后退
car.backward(speed=50)

# 停止
car.stop()

# 转向
car.turn_left(angle=45)   # 左转45度
car.turn_right(angle=45)  # 右转45度
car.center_steering()     # 转向回中

# 运行演示程序
car.demo()
```

### 2. 控制命令（串口/TCP）

通过串口或TCP服务器发送以下命令：

- `FORWARD [speed]` 或 `F [speed]` - 前进（速度0-100）
- `BACKWARD [speed]` 或 `B [speed]` - 后退（速度0-100）
- `STOP` 或 `S` - 停止
- `LEFT [angle]` 或 `L [angle]` - 左转（角度偏移）
- `RIGHT [angle]` 或 `R [angle]` - 右转（角度偏移）
- `STEER [angle]` - 设置转向角度（0-180度）
- `CENTER` 或 `C` - 转向回中
- `SPEED [value]` - 设置/查询速度
- `STATUS` - 查询状态
- `DEMO` - 运行演示程序

### 3. WiFi远程控制（可选）

在 `main.py` 中配置WiFi信息，然后启用TCP服务器：

```python
WIFI_SSID = "YourWiFiSSID"
WIFI_PASSWORD = "YourWiFiPassword"
SERVER_PORT = 8080
```

取消注释以下代码启用服务器：

```python
ip = setup_wifi()
if ip:
    start_server(car, SERVER_PORT)
```

## ⚙️ 技术说明

### DC 马达控制

- 使用 PWM 实现速度调节
- ULN2003 控制电机方向（正/反/停止）
- 支持 0-100% 速度调节

### 舵机控制

- PWM 频率：50Hz（标准舵机频率）
- 角度范围：0-180度
- 脉宽映射：0.5ms（0度）~ 2.5ms（180度）
- ESP32-C3 10bit PWM：0~1023

**占空比计算公式：**
```
duty = 26 + (angle/180) * 102
```

### 电源注意事项

- 马达电源与 ESP32‑C3 要分开供电
- GND 需要共地
- 马达电源：3–6V
- ESP32-C3：3.3V（通过稳压模块）
- 舵机：5V

## 🔧 四轮联动说明

- 四轮由机械四轮联动杆带动
- 马达扭矩大小决定车子启动和爬坡能力
- 如果输出不足 → 换低速高扭矩 3–6V DC 电机
- 如果想高速 → 选高转速电机，注意打印齿轮耐磨

## ✅ 特性

- ✅ ULN2003 控制电机方向（正/反/停止）
- ✅ PWM 可调速（0-100%）
- ✅ 舵机控制前轮转向（0-180度）
- ✅ 支持串口命令控制
- ✅ 支持TCP服务器远程控制（可选）
- ✅ 完整的错误处理
- ✅ 模块化设计，易于扩展

## 📝 示例代码

参见各文件的 `if __name__ == "__main__":` 部分进行独立测试。

