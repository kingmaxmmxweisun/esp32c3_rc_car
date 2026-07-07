#!/usr/bin/env python3
"""通过串口在 ESP32-C3 上运行双舵机测试"""

import sys
import time

import serial


PORT = "/dev/cu.usbmodem14701"
BAUD = 115200


def reset_board(ser):
  ser.dtr = False
  ser.rts = True
  time.sleep(0.1)
  ser.rts = False
  time.sleep(0.3)
  ser.reset_input_buffer()


def drain_serial(ser, seconds=1.0):
  end = time.time() + seconds
  while time.time() < end:
    waiting = ser.in_waiting
    if waiting:
      ser.read(waiting)
    else:
      time.sleep(0.05)


def interrupt_board(ser):
  for _ in range(5):
    ser.write(b"\x03")
    time.sleep(0.2)
  drain_serial(ser, 0.5)


def enter_raw_repl(ser):
  data = b""
  for attempt in range(5):
    ser.write(b"\x01")
    deadline = time.time() + 2.0
    while time.time() < deadline:
      waiting = ser.in_waiting
      if waiting:
        data += ser.read(waiting)
        if b"raw REPL" in data:
          return data.decode("utf-8", errors="replace")
      else:
        time.sleep(0.05)
    interrupt_board(ser)
  raise RuntimeError(f"无法进入 raw REPL: {data!r}")


def exec_raw(ser, code):
  ser.write(code.encode("utf-8"))
  ser.write(b"\x04")
  deadline = time.time() + 30
  output = b""
  while time.time() < deadline:
    chunk = ser.read(ser.in_waiting or 1)
    if chunk:
      output += chunk
      if b"\x04>" in output:
        break
    else:
      time.sleep(0.05)

  text = output.decode("utf-8", errors="replace")
  if "Traceback" in text:
    raise RuntimeError(text)
  return text


def main():
  port = sys.argv[1] if len(sys.argv) > 1 else PORT
  with open("/Users/user/esp32c3_rc_car/dual_servo_test.py", "r", encoding="utf-8") as f:
    test_code = f.read()

  with serial.Serial(port, BAUD, timeout=1) as ser:
    print(f"连接 {port} ...")
    reset_board(ser)
    drain_serial(ser, 1.5)
    interrupt_board(ser)
    enter_raw_repl(ser)
    print("上传并执行双舵机测试...")
    result = exec_raw(ser, test_code + "\nrun_test()\n")
    print(result)


if __name__ == "__main__":
  main()
