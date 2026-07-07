# ESP32-C3 RC Car 程序架构与模块通讯分析

## 📐 系统架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                      应用层 (Application Layer)              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  main.py                                             │  │
│  │  ├── RCCar (主控制器类)                               │  │
│  │  ├── handle_command (命令处理)                        │  │
│  │  ├── setup_wifi (WiFi配置)                           │  │
│  │  └── start_server (TCP服务器)                        │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      控制层 (Control Layer)                  │
│  ┌──────────────────────┐      ┌──────────────────────┐    │
│  │ MotorController      │      │ ServoController      │    │
│  │ (电机控制模块)        │      │ (舵机控制模块)        │    │
│  └──────────────────────┘      └──────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      硬件抽象层 (HAL Layer)                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  MicroPython machine 模块                            │  │
│  │  ├── Pin (GPIO控制)                                  │  │
│  │  ├── PWM (脉宽调制)                                   │  │
│  │  ├── network (网络)                                   │  │
│  │  └── socket (套接字)                                  │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      硬件层 (Hardware Layer)                  │
│  ESP32-C3 GPIO6/7 (电机)    │  GPIO5 (舵机)  │  WiFi模块   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 模块结构分析

### 1. 主控制模块 (main.py)

**职责：**
- 系统初始化和协调
- 命令解析和处理
- 网络服务（TCP服务器）
- 高层控制逻辑

**核心类/函数：**

#### RCCar 类
```python
class RCCar:
    - motor: MotorController      # 电机控制器实例
    - servo: ServoController      # 舵机控制器实例
```

**主要方法：**
- `forward(speed)` - 前进控制
- `backward(speed)` - 后退控制
- `stop()` - 停止控制
- `turn_left(angle)` - 左转控制
- `turn_right(angle)` - 右转控制
- `set_steering(angle)` - 设置转向角度
- `center_steering()` - 转向回中
- `demo()` - 演示程序

#### 命令处理函数
```python
handle_command(car, command)
```
- 解析文本命令
- 调用 RCCar 相应方法
- 返回执行结果

#### 网络服务函数
```python
setup_wifi()          # WiFi连接配置
start_server(car)     # TCP服务器启动
```

---

### 2. 电机控制模块 (motor_controller.py)

**职责：**
- ULN2003 驱动芯片控制
- PWM 速度调节
- 电机状态管理

**核心类：**

#### MotorController 类
```python
class MotorController:
    # 硬件接口
    - pwm1: PWM (GPIO6, IN1)
    - pwm2: PWM (GPIO7, IN2)
    
    # 状态变量
    - current_speed: int (0-100)
    - direction: str ("forward"/"backward"/"stop")
    - is_running: bool
```

**主要方法：**
- `forward(speed)` - 前进（IN1=PWM, IN2=0）
- `backward(speed)` - 后退（IN1=0, IN2=PWM）
- `stop()` - 停止（IN1=0, IN2=0）
- `brake()` - 制动（IN1=1, IN2=1）
- `set_speed(speed)` - 速度调节（保持方向）
- `status` (property) - 状态查询

**PWM 参数：**
- 频率：1000 Hz
- 占空比：0-1023 (对应速度 0-100%)
- 转换公式：`duty = speed * 10.23`

---

### 3. 舵机控制模块 (servo_controller.py)

**职责：**
- 9g 舵机角度控制
- PWM 信号生成
- 角度范围限制

**核心类：**

#### ServoController 类
```python
class ServoController:
    # 硬件接口
    - servo: PWM (GPIO5)
    
    # 状态变量
    - current_angle: int (0-180)
    - min_angle: int (0)
    - max_angle: int (180)
```

**主要方法：**
- `set_angle(angle)` - 设置角度（0-180度）
- `center()` - 回中（90度）
- `turn_left(angle_offset)` - 相对左转
- `turn_right(angle_offset)` - 相对右转
- `sweep(...)` - 扫动测试

**PWM 参数：**
- 频率：50 Hz（标准舵机频率）
- 周期：20 ms
- 脉宽范围：0.5 ms (0°) ~ 2.5 ms (180°)
- 占空比公式：`duty = 26 + (angle/180) * 102`
- 占空比范围：26 (0°) ~ 128 (180°)

---

## 🔄 模块通讯方式

### 1. 模块间调用关系

```
main.py (RCCar)
    │
    ├──> MotorController
    │       ├──> machine.Pin (GPIO6)
    │       └──> machine.PWM (GPIO6, GPIO7)
    │
    └──> ServoController
            ├──> machine.Pin (GPIO5)
            └──> machine.PWM (GPIO5)
```

### 2. 通讯接口

#### A. RCCar → MotorController

**方法调用：**
```python
# 前进
car.motor.forward(speed)      # speed: 0-100

# 后退
car.motor.backward(speed)

# 停止
car.motor.stop()

# 状态查询
car.motor.status              # 返回状态字符串
car.motor.current_speed       # 返回当前速度
car.motor.direction           # 返回方向
car.motor.is_running          # 返回运行状态
```

**数据流向：**
```
RCCar.forward(speed)
  ↓
MotorController.forward(speed)
  ↓
计算PWM占空比: duty = speed * 10.23
  ↓
pwm1.duty(duty), pwm2.duty(0)
  ↓
硬件: GPIO6输出PWM, GPIO7输出0
  ↓
ULN2003驱动芯片
  ↓
电机运转
```

#### B. RCCar → ServoController

**方法调用：**
```python
# 设置角度
car.servo.set_angle(angle)    # angle: 0-180

# 相对转向
car.servo.turn_left(offset)
car.servo.turn_right(offset)

# 状态查询
car.servo.current_angle       # 返回当前角度
```

**数据流向：**
```
RCCar.set_steering(angle)
  ↓
ServoController.set_angle(angle)
  ↓
计算PWM占空比: duty = 26 + (angle/180) * 102
  ↓
servo.duty(duty)
  ↓
硬件: GPIO5输出50Hz PWM信号
  ↓
舵机转到指定角度
```

### 3. 命令处理流程

```
外部命令输入 (TCP/串口)
    ↓
handle_command(car, command)
    ↓
命令解析和验证
    ↓
调用 RCCar 相应方法
    │
    ├──> motor.forward/backward/stop
    │       ↓
    │    MotorController 执行
    │
    └──> servo.set_angle/turn_left/turn_right
            ↓
         ServoController 执行
    ↓
返回执行结果
```

---

## 🔀 数据流向分析

### 1. 前进命令数据流

```
用户命令: "FORWARD 50"
    ↓
TCP/串口接收
    ↓
handle_command(car, "FORWARD 50")
    ↓
解析: cmd="FORWARD", speed=50
    ↓
car.forward(50)
    ↓
self.motor.forward(50)
    ↓
MotorController.forward(50):
    - speed = 50
    - duty = 50 * 10.23 = 511
    - pwm1.duty(511)
    - pwm2.duty(0)
    - 更新状态: current_speed=50, direction="forward"
    ↓
硬件输出:
    - GPIO6: PWM 占空比 50%
    - GPIO7: 低电平
    ↓
ULN2003: IN1=高, IN2=低
    ↓
电机: 正转，50%速度
```

### 2. 转向命令数据流

```
用户命令: "LEFT 45"
    ↓
handle_command(car, "LEFT 45")
    ↓
car.turn_left(45)
    ↓
读取当前角度: servo.current_angle
计算新角度: new_angle = current_angle - 45
    ↓
self.servo.set_angle(new_angle)
    ↓
ServoController.set_angle(new_angle):
    - 限制角度范围: 0-180
    - duty = 26 + (new_angle/180) * 102
    - servo.duty(duty)
    - 更新状态: current_angle = new_angle
    ↓
硬件输出:
    - GPIO5: 50Hz PWM，对应角度占空比
    ↓
舵机: 转到新角度
```

### 3. 状态查询数据流

```
用户命令: "STATUS"
    ↓
handle_command(car, "STATUS")
    ↓
读取状态:
    - car.motor.status          # 查询属性
    - car.servo.current_angle   # 查询属性
    ↓
MotorController.status (property):
    - 读取: current_speed, direction, is_running
    - 格式化: "前进 50%" 或 "停止"
    ↓
ServoController.current_angle:
    - 返回: 当前角度值 (int)
    ↓
组合状态字符串: "电机: 前进 50%, 转向: 90°"
    ↓
返回给用户
```

---

## 🎯 控制流程分析

### 1. 系统初始化流程

```
程序启动 (main())
    ↓
创建 RCCar 实例
    ↓
RCCar.__init__():
    ├──> MotorController(pin1=6, pin2=7)
    │       ├──> 创建 PWM 对象
    │       ├──> 设置 PWM 频率 1000Hz
    │       └──> motor.stop() (初始化停止)
    │
    └──> ServoController(pin=5)
            ├──> 创建 PWM 对象
            ├──> 设置 PWM 频率 50Hz
            └──> servo.set_angle(90) (初始化中位)
    ↓
系统就绪
```

### 2. 运行模式

#### 模式A: 演示模式
```
main()
    ↓
car.demo()
    ↓
依次执行:
    1. 舵机测试 (左-中-右-中)
    2. 电机测试 (前进-停止-后退-停止)
    3. 组合测试 (转向+前进)
```

#### 模式B: TCP服务器模式（可选）
```
main()
    ↓
setup_wifi()
    ↓ (如果成功)
start_server(car)
    ↓
循环:
    - 等待TCP连接
    - 接收命令
    - handle_command(car, command)
    - 发送响应
```

#### 模式C: 交互模式（当前实现）
```
main()
    ↓
car.demo() (先运行演示)
    ↓
进入循环 (等待中断)
    - 可通过串口输入命令
    - 或通过其他方式控制
```

---

## 🔌 接口定义

### 1. MotorController 接口

| 方法/属性 | 参数 | 返回值 | 说明 |
|----------|------|--------|------|
| `forward(speed)` | speed: int (0-100) | None | 前进 |
| `backward(speed)` | speed: int (0-100) | None | 后退 |
| `stop()` | None | None | 停止 |
| `brake()` | None | None | 制动 |
| `set_speed(speed)` | speed: int (0-100) | None | 速度调节 |
| `status` (property) | None | str | 状态字符串 |
| `current_speed` (property) | None | int | 当前速度 |
| `direction` (property) | None | str | 方向 |
| `is_running` (property) | None | bool | 运行状态 |

### 2. ServoController 接口

| 方法/属性 | 参数 | 返回值 | 说明 |
|----------|------|--------|------|
| `set_angle(angle)` | angle: int (0-180) | None | 设置角度 |
| `center()` | None | None | 回中 |
| `turn_left(offset)` | offset: int | None | 左转 |
| `turn_right(offset)` | offset: int | None | 右转 |
| `sweep(...)` | 多个参数 | None | 扫动测试 |
| `current_angle` (property) | None | int | 当前角度 |

### 3. RCCar 接口

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `forward(speed)` | speed: int (0-100) | None | 前进 |
| `backward(speed)` | speed: int (0-100) | None | 后退 |
| `stop()` | None | None | 停止 |
| `turn_left(angle)` | angle: int | None | 左转 |
| `turn_right(angle)` | angle: int | None | 右转 |
| `set_steering(angle)` | angle: int (0-180) | None | 设置转向 |
| `center_steering()` | None | None | 转向回中 |
| `demo()` | None | None | 演示程序 |

### 4. 命令接口（TCP/串口）

| 命令 | 参数 | 响应 | 说明 |
|------|------|------|------|
| `FORWARD [speed]` | speed: int (可选) | "OK: 前进 X%" | 前进 |
| `BACKWARD [speed]` | speed: int (可选) | "OK: 后退 X%" | 后退 |
| `STOP` | None | "OK: 停止" | 停止 |
| `LEFT [angle]` | angle: int (可选) | "OK: 左转 X°" | 左转 |
| `RIGHT [angle]` | angle: int (可选) | "OK: 右转 X°" | 右转 |
| `STEER [angle]` | angle: int | "OK: 转向 X°" | 设置转向 |
| `CENTER` | None | "OK: 转向回中" | 回中 |
| `SPEED [value]` | value: int (可选) | "OK: 速度 X%" | 速度设置/查询 |
| `STATUS` | None | "OK: 状态信息" | 状态查询 |
| `DEMO` | None | "OK: 演示完成" | 运行演示 |

---

## 📊 状态管理

### 1. 电机状态机

```
[停止] ←─→ [前进] ←─→ [后退]
  │          │          │
  └──────────┴──────────┘
          (可通过stop进入)
```

**状态转换：**
- `stop()` → 停止状态
- `forward(speed)` → 前进状态
- `backward(speed)` → 后退状态
- `brake()` → 制动状态（特殊）

### 2. 舵机状态

**状态变量：**
- `current_angle`: 0-180 (连续值)
- 无离散状态，只有角度值

**状态转换：**
- `set_angle(angle)` → 直接设置角度
- `turn_left/right(offset)` → 相对调整角度
- `center()` → 设置为90度

### 3. 系统状态

**RCCar 状态组成：**
- 电机状态：通过 `motor.status`, `motor.is_running` 查询
- 舵机状态：通过 `servo.current_angle` 查询
- 组合状态：通过 `STATUS` 命令获取

---

## 🔐 数据封装与访问控制

### 1. 封装层次

```
应用层 (main.py)
    ├── 直接访问 RCCar 方法（高层接口）
    └── 间接访问 Motor/Servo（通过RCCar）

控制层 (motor_controller.py, servo_controller.py)
    ├── 封装硬件操作
    ├── 状态管理
    └── 参数验证和限制

硬件抽象层 (machine模块)
    └── 直接硬件操作
```

### 2. 数据访问方式

**MotorController:**
- 状态变量：通过 property 访问（只读）
- 控制方法：公共方法调用

**ServoController:**
- 状态变量：直接属性访问（`current_angle`）
- 控制方法：公共方法调用

**RCCar:**
- 内部状态：封装在子模块中
- 外部访问：通过 RCCar 方法

---

## 🚨 错误处理

### 1. 参数验证

**MotorController:**
- `speed` 限制在 0-100 范围
- PWM 占空比自动计算和限制

**ServoController:**
- `angle` 限制在 min_angle ~ max_angle 范围
- PWM 占空比自动计算

**handle_command:**
- 命令格式验证
- 参数类型转换（int）
- 异常捕获和错误返回

### 2. 硬件异常

- PWM 初始化失败：在初始化时抛出异常
- 网络连接失败：返回 None，使用本地模式
- TCP 连接错误：捕获异常，继续循环

---

## 💡 设计模式

### 1. 组合模式 (Composition)

```
RCCar 包含 MotorController 和 ServoController
而不是继承它们
```

### 2. 策略模式 (Strategy)

```
RCCar 的 forward/backward 方法
调用 MotorController 的不同策略
```

### 3. 外观模式 (Facade)

```
RCCar 作为外观类
简化了 MotorController 和 ServoController 的使用
```

---

## 🔄 时序图示例

### 前进命令时序

```
用户/TCP客户端          main.py            RCCar          MotorController     硬件
    │                    │                  │                  │                │
    │---"FORWARD 50"---->│                  │                  │                │
    │                    │---handle_command-│                  │                │
    │                    │                  │                  │                │
    │                    │                  │---forward(50)---->│                │
    │                    │                  │                  │                │
    │                    │                  │                  │---PWM控制------>│
    │                    │                  │                  │                │
    │                    │                  │                  │<--状态更新------│
    │                    │                  │<--返回-----------│                │
    │                    │<--"OK: 前进 50%"--│                  │                │
    │<--"OK: 前进 50%"---│                  │                  │                │
```

---

## 📝 总结

### 架构特点

1. **分层设计**：应用层 → 控制层 → 硬件抽象层 → 硬件层
2. **模块化**：每个模块职责单一，易于维护
3. **封装良好**：硬件细节封装在控制模块中
4. **接口清晰**：每个模块提供明确的接口

### 通讯方式

1. **直接方法调用**：RCCar → MotorController/ServoController
2. **属性访问**：状态查询通过 property 或直接属性
3. **命令接口**：外部通过文本命令控制
4. **网络通讯**：TCP 服务器提供远程控制

### 数据流

1. **控制流**：命令 → 解析 → RCCar → 控制器 → 硬件
2. **状态流**：硬件 → 控制器状态 → RCCar 组合 → 用户查询
3. **反馈流**：执行结果 → 状态更新 → 返回响应

