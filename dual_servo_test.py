"""
双舵机测试 - GPIO5 + GPIO6
在 ESP32-C3 拓展板上测试两个 9g 舵机
"""

from machine import Pin, PWM
import time


def angle_to_duty(angle):
    angle = max(0, min(180, angle))
    return int(26 + (angle / 180) * 102)


class DualServoTest:
    def __init__(self, pin1=5, pin2=6, freq=50):
        self.pins = (pin1, pin2)
        self.servos = []
        for pin in (pin1, pin2):
            pwm = PWM(Pin(pin))
            pwm.freq(freq)
            self.servos.append(pwm)
            print(f"舵机 GPIO{pin} 初始化完成 ({freq}Hz)")

    def set_angle(self, index, angle):
        duty = angle_to_duty(angle)
        self.servos[index].duty(duty)
        print(f"舵机{index + 1} (GPIO{self.pins[index]}) -> {angle}°")

    def set_both(self, angle1, angle2):
        self.set_angle(0, angle1)
        self.set_angle(1, angle2)

    def center(self):
        self.set_both(90, 90)

    def deinit(self):
        for servo in self.servos:
            servo.deinit()


def run_test():
    print("=" * 40)
    print("双舵机测试开始 GPIO5 + GPIO6")
    print("=" * 40)

    test = DualServoTest(pin1=5, pin2=6)

    try:
        print("\n[1/6] 回中 90°...")
        test.center()
        time.sleep(1.5)

        print("\n[2/6] 舵机1 左转 45°, 舵机2 保持中位...")
        test.set_both(45, 90)
        time.sleep(1.5)

        print("\n[3/6] 舵机1 回中, 舵机2 右转 135°...")
        test.set_both(90, 135)
        time.sleep(1.5)

        print("\n[4/6] 两舵机对称展开 45° / 135°...")
        test.set_both(45, 135)
        time.sleep(1.5)

        print("\n[5/6] 交替摆动...")
        for _ in range(3):
            test.set_both(30, 150)
            time.sleep(0.8)
            test.set_both(150, 30)
            time.sleep(0.8)

        print("\n[6/6] 回中...")
        test.center()
        time.sleep(1)

        print("\n✓ 双舵机测试完成")
    except KeyboardInterrupt:
        print("\n测试中断，舵机回中")
        test.center()
    finally:
        test.deinit()


if __name__ == "__main__":
    run_test()
