"""
ESP32-C3 Mini RC Car 主控制程序
硬件: ESP32-C3 + ULN2003 + 3-6V DC Motor + 9g舵机
"""

from machine import Pin, PWM
import time
import network
import socket
from motor_controller import MotorController
from servo_controller import ServoController

# WiFi配置（可选，用于远程控制）
WIFI_SSID = "YourWiFiSSID"
WIFI_PASSWORD = "YourWiFiPassword"
SERVER_PORT = 8080

class RCCar:
    def __init__(self):
        """初始化RC Car控制器"""
        # 初始化电机控制器（ULN2003）
        # 注意：根据实际开发板引脚图，GPIO14和GPIO15不存在
        # 请根据您的开发板修改为实际可用引脚（如GPIO6和GPIO7）
        self.motor = MotorController(pin1=6, pin2=7)  # 修改为实际引脚
        
        # 初始化舵机控制器（前轮转向）
        self.servo = ServoController(pin=5)
        
        # 设置初始状态
        self.servo.set_angle(90)  # 舵机中位
        self.motor.stop()  # 电机停止
        
        print("RC Car 初始化完成")
        print(f"电机控制引脚: GPIO{self.motor.pin1}, GPIO{self.motor.pin2}")
        print(f"舵机控制引脚: GPIO{self.servo.pin}")
    
    def forward(self, speed=100):
        """前进"""
        self.motor.forward(speed)
        print(f"前进 - 速度: {speed}%")
    
    def backward(self, speed=100):
        """后退"""
        self.motor.backward(speed)
        print(f"后退 - 速度: {speed}%")
    
    def stop(self):
        """停止"""
        self.motor.stop()
        print("停止")
    
    def turn_left(self, angle=45):
        """左转（相对于中位）"""
        current_angle = self.servo.current_angle
        new_angle = max(0, current_angle - angle)
        self.servo.set_angle(new_angle)
        print(f"左转 - 角度: {new_angle}°")
    
    def turn_right(self, angle=45):
        """右转（相对于中位）"""
        current_angle = self.servo.current_angle
        new_angle = min(180, current_angle + angle)
        self.servo.set_angle(new_angle)
        print(f"右转 - 角度: {new_angle}°")
    
    def set_steering(self, angle):
        """设置转向角度（0-180度）"""
        self.servo.set_angle(angle)
        print(f"转向角度: {angle}°")
    
    def center_steering(self):
        """转向回中"""
        self.servo.set_angle(90)
        print("转向回中")
    
    def demo(self):
        """演示程序"""
        print("\n=== RC Car 演示程序 ===")
        
        # 舵机测试
        print("舵机测试...")
        self.servo.set_angle(45)   # 左转
        time.sleep(1)
        self.servo.set_angle(90)   # 回中
        time.sleep(1)
        self.servo.set_angle(135)  # 右转
        time.sleep(1)
        self.servo.set_angle(90)   # 回中
        time.sleep(1)
        
        # 电机测试
        print("电机测试...")
        self.motor.forward(50)     # 50%速度前进
        time.sleep(2)
        self.motor.stop()
        time.sleep(0.5)
        self.motor.backward(50)    # 50%速度后退
        time.sleep(2)
        self.motor.stop()
        time.sleep(0.5)
        
        # 组合测试
        print("组合测试...")
        self.servo.set_angle(60)   # 左转
        self.motor.forward(70)     # 前进
        time.sleep(2)
        self.motor.stop()
        self.servo.set_angle(90)   # 回中
        
        print("演示完成！")


def setup_wifi():
    """配置WiFi连接"""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print(f"正在连接WiFi: {WIFI_SSID}")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        
        # 等待连接，最多等待10秒
        timeout = 0
        while not wlan.isconnected() and timeout < 10:
            time.sleep(1)
            timeout += 1
            print(".", end="")
        
        if wlan.isconnected():
            print(f"\nWiFi连接成功!")
            print(f"IP地址: {wlan.ifconfig()[0]}")
            return wlan.ifconfig()[0]
        else:
            print("\nWiFi连接失败，使用本地模式")
            return None
    else:
        print(f"WiFi已连接: {wlan.ifconfig()[0]}")
        return wlan.ifconfig()[0]


def handle_command(car, command):
    """处理控制命令"""
    cmd_parts = command.strip().upper().split()
    
    if not cmd_parts:
        return "ERROR: 无效命令"
    
    cmd = cmd_parts[0]
    
    try:
        if cmd == "FORWARD" or cmd == "F":
            speed = int(cmd_parts[1]) if len(cmd_parts) > 1 else 100
            car.forward(speed)
            return f"OK: 前进 {speed}%"
        
        elif cmd == "BACKWARD" or cmd == "B":
            speed = int(cmd_parts[1]) if len(cmd_parts) > 1 else 100
            car.backward(speed)
            return f"OK: 后退 {speed}%"
        
        elif cmd == "STOP" or cmd == "S":
            car.stop()
            return "OK: 停止"
        
        elif cmd == "LEFT" or cmd == "L":
            angle = int(cmd_parts[1]) if len(cmd_parts) > 1 else 45
            car.turn_left(angle)
            return f"OK: 左转 {angle}°"
        
        elif cmd == "RIGHT" or cmd == "R":
            angle = int(cmd_parts[1]) if len(cmd_parts) > 1 else 45
            car.turn_right(angle)
            return f"OK: 右转 {angle}°"
        
        elif cmd == "STEER":
            angle = int(cmd_parts[1])
            if 0 <= angle <= 180:
                car.set_steering(angle)
                return f"OK: 转向 {angle}°"
            else:
                return "ERROR: 角度范围 0-180"
        
        elif cmd == "CENTER" or cmd == "C":
            car.center_steering()
            return "OK: 转向回中"
        
        elif cmd == "SPEED":
            if len(cmd_parts) > 1:
                speed = int(cmd_parts[1])
                if car.motor.is_running:
                    if car.motor.direction == "forward":
                        car.forward(speed)
                    else:
                        car.backward(speed)
                return f"OK: 速度 {speed}%"
            else:
                return f"当前速度: {car.motor.current_speed}%"
        
        elif cmd == "STATUS":
            status = f"电机: {car.motor.status}, 转向: {car.servo.current_angle}°"
            return f"OK: {status}"
        
        elif cmd == "DEMO":
            car.demo()
            return "OK: 演示完成"
        
        else:
            return "ERROR: 未知命令"
    
    except (ValueError, IndexError) as e:
        return f"ERROR: 参数错误 - {e}"


def start_server(car, port=8080):
    """启动TCP服务器接收控制命令"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('0.0.0.0', port))
        sock.listen(1)
        sock.settimeout(1.0)  # 设置超时，避免阻塞
        
        print(f"TCP服务器启动，端口: {port}")
        print("等待连接...")
        
        while True:
            try:
                conn, addr = sock.accept()
                print(f"客户端连接: {addr}")
                
                while True:
                    try:
                        data = conn.recv(1024)
                        if not data:
                            break
                        
                        command = data.decode('utf-8').strip()
                        print(f"收到命令: {command}")
                        
                        response = handle_command(car, command)
                        conn.send(response.encode('utf-8'))
                        
                    except Exception as e:
                        print(f"处理命令错误: {e}")
                        break
                
                conn.close()
                print("客户端断开连接")
                
            except OSError:  # 超时，继续循环
                time.sleep(0.1)
                continue
    
    except Exception as e:
        print(f"服务器错误: {e}")


def main():
    """主程序"""
    print("=" * 40)
    print("ESP32-C3 Mini RC Car 控制系统")
    print("=" * 40)
    
    # 初始化RC Car
    car = RCCar()
    
    # 可选：连接WiFi并启动服务器
    # ip = setup_wifi()
    # if ip:
    #     start_server(car, SERVER_PORT)
    
    # 或者直接运行演示程序
    print("\n运行演示程序...")
    car.demo()
    
    # 或者进入交互模式（通过串口）
    print("\n进入交互模式（通过串口发送命令）")
    print("可用命令: FORWARD [speed], BACKWARD [speed], STOP,")
    print("          LEFT [angle], RIGHT [angle], STEER [angle],")
    print("          CENTER, SPEED [value], STATUS, DEMO")
    
    while True:
        try:
            # 这里可以通过串口输入命令
            # 实际使用时可以通过Web界面或蓝牙控制
            time.sleep(1)
        except KeyboardInterrupt:
            print("\n程序退出")
            car.stop()
            car.center_steering()
            break


if __name__ == "__main__":
    main()

