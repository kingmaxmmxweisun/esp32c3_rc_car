# SMARS Rover - ESP32-C3 SuperMini

基于 [Hackster SMARS RC Rover](https://www.hackster.io/peperusnak/smars-rc-rover-esp32-360-degree-servo-99895b) 改写，适配 ESP32-C3 SuperMini + 双 360° 连续舵机。

## 硬件接线

| 部件 | 连接 |
|------|------|
| 左轮 360° 舵机 信号 | **GPIO 7** |
| 右轮 360° 舵机 信号 | **GPIO 9** |
| 两个舵机 VCC | 18650 盾 **5V** |
| 两个舵机 GND | **GND**（与 ESP32 共地） |
| 1000µF 电容 | 并联在 5V 与 GND 之间（靠近舵机） |
| ESP32-C3 供电 | 扩展板 5V 或 USB（上传时用 USB） |

> **重要**: 上传程序时只接 USB，不要同时接电池！

## Arduino IDE 设置

1. 开发板: `ESP32C3 Dev Module`
2. USB CDC On Boot: `Enabled`
3. 库: **ESP32Servo** (Kevin Harrington)
4. 打开 `smars_rover.ino` 并上传

也可用 arduino-cli:

```bash
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc,UploadSpeed=921600 smars_rover
arduino-cli upload -p /dev/cu.usbmodem* --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc,UploadSpeed=921600 smars_rover
```

## 手机控制 - WiFi

1. 连接 WiFi **`SMARS-Rover`**，密码 **`rover1234`**
2. 浏览器打开 **http://192.168.4.1**
3. 左右滑块控制两侧履带，松开自动停车

## 手机控制 - BLE

1. 用 **nRF Connect** 连接 `SMARS-Rover`
2. 向 Drive 特征写入 `0.5,0.5`（前进）或 `0,0`（停车）

## 舵机停止位校准

上电慢转时，在浏览器访问（微秒 us，默认 1500）:

- 慢正转 → 减小: `http://192.168.4.1/trim?l=1480&r=1480`
- 慢反转 → 增大: `http://192.168.4.1/trim?l=1520&r=1520`
- 左右分别调: `/trim?l=1480&r=1520`

也可在 `smars_rover.ino` 里改 `stopUsLeft` / `stopUsRight` 默认值。

## 故障排查

| 现象 | 处理 |
|------|------|
| 上电自转 | `/trim` 微调；检查共地；确认是 360° 舵机 |
| 舵机不动 | 检查 5V、信号线 GPIO7/9 |
| WiFi 搜不到 | 等几秒重启；重新烧录固件 |
