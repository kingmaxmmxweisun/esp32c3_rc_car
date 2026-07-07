"""
ULN2003 电机驱动控制器
支持正反转、停止和PWM调速
"""

from machine import Pin, PWM
import time


class MotorController:
    """ULN2003电机控制器"""
    
    def __init__(self, pin1=6, pin2=7, pwm_freq=1000):
        """
        初始化电机控制器
        
        参数:
            pin1: ULN2003 IN1 引脚 (GPIO6，根据实际开发板修改)
            pin2: ULN2003 IN2 引脚 (GPIO7，根据实际开发板修改)
            pwm_freq: PWM频率 (默认1000Hz)
        
        注意: 默认引脚已更新为GPIO6和GPIO7，适配ESP32-C3开发板。
              如果您的开发板不同，请在main.py中传入正确的引脚号。
        """
        self.pin1 = pin1
        self.pin2 = pin2
        
        # 创建PWM对象用于调速
        self.pwm1 = PWM(Pin(pin1))
        self.pwm2 = PWM(Pin(pin2))
        self.pwm1.freq(pwm_freq)
        self.pwm2.freq(pwm_freq)
        
        # 状态变量
        self.current_speed = 0
        self.direction = None  # "forward", "backward", "stop"
        self.is_running = False
        
        # 初始状态：停止
        self.stop()
        
        print(f"电机控制器初始化完成 (GPIO{pin1}, GPIO{pin2})")
    
    def forward(self, speed=100):
        """
        电机前进
        
        参数:
            speed: 速度百分比 (0-100)
        """
        speed = max(0, min(100, speed))  # 限制在0-100范围
        duty = int(speed * 10.23)  # 转换为0-1023的占空比
        
        self.pwm1.duty(duty)
        self.pwm2.duty(0)
        
        self.current_speed = speed
        self.direction = "forward"
        self.is_running = True
    
    def backward(self, speed=100):
        """
        电机后退
        
        参数:
            speed: 速度百分比 (0-100)
        """
        speed = max(0, min(100, speed))  # 限制在0-100范围
        duty = int(speed * 10.23)  # 转换为0-1023的占空比
        
        self.pwm1.duty(0)
        self.pwm2.duty(duty)
        
        self.current_speed = speed
        self.direction = "backward"
        self.is_running = True
    
    def stop(self):
        """电机停止"""
        self.pwm1.duty(0)
        self.pwm2.duty(0)
        
        self.current_speed = 0
        self.direction = "stop"
        self.is_running = False
    
    def brake(self):
        """
        电机制动（短路制动）
        注意：此方法会使电机两端短路，产生制动效果
        但可能对某些电机造成损伤，谨慎使用
        """
        self.pwm1.duty(1023)  # 最大占空比
        self.pwm2.duty(1023)  # 最大占空比
        
        self.current_speed = 0
        self.direction = "brake"
        self.is_running = False
    
    def set_speed(self, speed):
        """
        设置速度（保持当前方向）
        
        参数:
            speed: 速度百分比 (0-100)
        """
        if self.direction == "forward":
            self.forward(speed)
        elif self.direction == "backward":
            self.backward(speed)
        else:
            # 如果当前停止，默认前进
            self.forward(speed)
    
    @property
    def status(self):
        """获取电机状态字符串"""
        if not self.is_running:
            return "停止"
        elif self.direction == "forward":
            return f"前进 {self.current_speed}%"
        elif self.direction == "backward":
            return f"后退 {self.current_speed}%"
        else:
            return "未知"
    
    def deinit(self):
        """释放资源"""
        self.stop()
        self.pwm1.deinit()
        self.pwm2.deinit()


# 测试代码
if __name__ == "__main__":
    print("电机控制器测试")
    motor = MotorController(pin1=6, pin2=7)  # 使用默认引脚GPIO6和GPIO7
    
    try:
        # 前进测试
        print("前进 50%...")
        motor.forward(50)
        time.sleep(2)
        
        # 停止
        print("停止...")
        motor.stop()
        time.sleep(1)
        
        # 后退测试
        print("后退 50%...")
        motor.backward(50)
        time.sleep(2)
        
        # 停止
        print("停止...")
        motor.stop()
        time.sleep(1)
        
        # 速度渐变测试
        print("速度渐变测试...")
        for speed in range(0, 101, 10):
            motor.forward(speed)
            print(f"速度: {speed}%")
            time.sleep(0.2)
        
        motor.stop()
        print("测试完成")
        
    except KeyboardInterrupt:
        print("\n测试中断")
        motor.stop()
    finally:
        motor.deinit()

