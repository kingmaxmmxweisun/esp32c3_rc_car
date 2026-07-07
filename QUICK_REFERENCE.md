# 程序逻辑快速参考

## 🔄 核心数据流

```
用户命令 → 命令解析 → RCCar → 控制器 → 硬件执行
                ↓
            返回结果
```

## 📊 模块关系图

```
main.py (主程序)
│
├─ RCCar (主控制器)
│   ├─ motor: MotorController
│   │   ├─ GPIO6 (PWM, 1000Hz)
│   │   └─ GPIO7 (PWM, 1000Hz)
│   │
│   └─ servo: ServoController
│       └─ GPIO5 (PWM, 50Hz)
│
├─ handle_command() (命令处理)
├─ setup_wifi() (WiFi配置)
└─ start_server() (TCP服务器)
```

## 🎯 控制流程

### 前进控制
```
FORWARD 50
  → handle_command()
  → car.forward(50)
  → motor.forward(50)
  → PWM占空比 = 50 * 10.23 = 511
  → GPIO6输出PWM(50%), GPIO7=0
  → 电机前进
```

### 转向控制
```
LEFT 45
  → handle_command()
  → car.turn_left(45)
  → servo.set_angle(current - 45)
  → PWM占空比 = 26 + (angle/180)*102
  → GPIO5输出50Hz PWM
  → 舵机左转
```

## 🔌 关键接口

### RCCar 主要方法
- `forward(speed)` - 前进
- `backward(speed)` - 后退  
- `stop()` - 停止
- `turn_left(angle)` - 左转
- `turn_right(angle)` - 右转
- `set_steering(angle)` - 设置转向角度
- `center_steering()` - 转向回中

### MotorController 状态
- `current_speed` - 当前速度 (0-100)
- `direction` - 方向 ("forward"/"backward"/"stop")
- `is_running` - 是否运行 (bool)
- `status` - 状态字符串

### ServoController 状态
- `current_angle` - 当前角度 (0-180)

## 📡 通讯方式

1. **直接调用** - RCCar → Motor/Servo (方法调用)
2. **状态查询** - 通过属性访问
3. **命令接口** - 文本命令 (TCP/串口)
4. **网络通讯** - TCP服务器 (可选)

## ⚡ PWM参数

### 电机 (MotorController)
- 频率: 1000 Hz
- 占空比: 0-1023 (对应速度 0-100%)
- 公式: `duty = speed * 10.23`

### 舵机 (ServoController)  
- 频率: 50 Hz
- 占空比: 26-128 (对应角度 0-180°)
- 公式: `duty = 26 + (angle/180) * 102`

## 🎮 命令列表

| 命令 | 参数 | 功能 |
|------|------|------|
| FORWARD [speed] | 速度 0-100 | 前进 |
| BACKWARD [speed] | 速度 0-100 | 后退 |
| STOP | - | 停止 |
| LEFT [angle] | 角度 | 左转 |
| RIGHT [angle] | 角度 | 右转 |
| STEER [angle] | 角度 0-180 | 设置转向 |
| CENTER | - | 转向回中 |
| SPEED [value] | 速度 0-100 | 设置速度 |
| STATUS | - | 查询状态 |
| DEMO | - | 运行演示 |

## 🔐 状态管理

### 电机状态
```
停止 ←→ 前进 ←→ 后退
```

### 舵机状态
- 连续角度值 (0-180度)
- 无离散状态

## 💡 设计特点

1. **分层架构** - 应用层/控制层/硬件层清晰分离
2. **模块化设计** - 每个模块职责单一
3. **封装良好** - 硬件细节隐藏在控制器中
4. **接口统一** - 通过RCCar统一访问

