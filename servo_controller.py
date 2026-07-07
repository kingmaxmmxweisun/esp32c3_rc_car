"""
9g微型舵机控制器
用于控制前轮转向
"""

from machine import Pin, PWM
import time


class ServoController:
    """舵机控制器（9g微型舵机）"""
    
    def __init__(self, pin=5, freq=50, min_angle=0, max_angle=180):
        """
        初始化舵机控制器
        
        参数:
            pin: PWM信号引脚 (GPIO5)
            freq: PWM频率 (默认50Hz，标准舵机频率)
            min_angle: 最小角度 (默认0度)
            max_angle: 最大角度 (默认180度)
        """
        self.pin = pin
        self.freq = freq
        self.min_angle = min_angle
        self.max_angle = max_angle
        
        # 创建PWM对象
        self.servo = PWM(Pin(pin))
        self.servo.freq(freq)
        
        # 当前角度
        self.current_angle = 90  # 默认中位
        
        # 初始状态：中位
        self.set_angle(90)
        
        print(f"舵机控制器初始化完成 (GPIO{pin}, {freq}Hz)")
    
    def set_angle(self, angle):
        """
        设置舵机角度
        
        参数:
            angle: 角度值 (0-180度)
        
        说明:
            ESP32 10bit PWM映射 0~1023
            脉宽0.5~2.5ms对应占空比
            duty = 26 + (angle/180)*102
        """
        # 限制角度范围
        angle = max(self.min_angle, min(self.max_angle, angle))
        
        # 计算占空比
        # 50Hz PWM周期 = 20ms
        # 0.5ms脉宽对应角度0度，2.5ms脉宽对应角度180度
        # duty = 26 + (angle/180)*102
        duty = int(26 + (angle / 180) * 102)
        
        # 设置占空比
        self.servo.duty(duty)
        
        # 更新当前角度
        self.current_angle = angle
    
    def center(self):
        """转向回中（90度）"""
        self.set_angle(90)
    
    def turn_left(self, angle_offset=45):
        """
        左转（相对于中位）
        
        参数:
            angle_offset: 左转角度偏移量
        """
        new_angle = self.current_angle - angle_offset
        self.set_angle(new_angle)
    
    def turn_right(self, angle_offset=45):
        """
        右转（相对于中位）
        
        参数:
            angle_offset: 右转角度偏移量
        """
        new_angle = self.current_angle + angle_offset
        self.set_angle(new_angle)
    
    def sweep(self, start_angle=0, end_angle=180, step=1, delay=0.01):
        """
        舵机扫动测试
        
        参数:
            start_angle: 起始角度
            end_angle: 结束角度
            step: 步进角度
            delay: 每步延迟（秒）
        """
        if start_angle < end_angle:
            angles = range(start_angle, end_angle + 1, step)
        else:
            angles = range(start_angle, end_angle - 1, -step)
        
        for angle in angles:
            self.set_angle(angle)
            time.sleep(delay)
    
    def deinit(self):
        """释放资源"""
        self.servo.deinit()


# 测试代码
if __name__ == "__main__":
    print("舵机控制器测试")
    servo = ServoController(pin=5)
    
    try:
        # 中位测试
        print("中位 (90°)...")
        servo.set_angle(90)
        time.sleep(1)
        
        # 左转测试
        print("左转 (45°)...")
        servo.set_angle(45)
        time.sleep(1)
        
        # 右转测试
        print("右转 (135°)...")
        servo.set_angle(135)
        time.sleep(1)
        
        # 回中
        print("回中 (90°)...")
        servo.set_angle(90)
        time.sleep(1)
        
        # 扫动测试
        print("扫动测试...")
        servo.sweep(0, 180, 5, 0.05)
        servo.sweep(180, 0, 5, 0.05)
        
        # 回中
        servo.center()
        print("测试完成")
        
    except KeyboardInterrupt:
        print("\n测试中断")
        servo.center()
    finally:
        servo.deinit()

