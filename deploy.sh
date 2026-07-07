#!/bin/bash

# ESP32-C3 RC Car 代码部署脚本
# 使用方法: ./deploy.sh [串口路径]
# 示例: ./deploy.sh /dev/tty.usbserial-1410

# 默认串口（请根据实际情况修改）
DEFAULT_PORT="/dev/tty.usbserial-1410"

# 获取串口参数，如果没有提供则使用默认值
PORT="${1:-$DEFAULT_PORT}"

echo "=========================================="
echo "ESP32-C3 RC Car 代码部署工具"
echo "=========================================="
echo "串口: $PORT"
echo ""

# 检查串口是否存在
if [ ! -e "$PORT" ]; then
    echo "❌ 错误: 串口 $PORT 不存在"
    echo ""
    echo "可用串口列表:"
    ls /dev/tty.* | grep -E "(usb|serial)" || echo "  未找到USB串口"
    echo ""
    echo "使用方法: ./deploy.sh [串口路径]"
    echo "示例: ./deploy.sh /dev/tty.usbserial-1410"
    exit 1
fi

# 检查工具
if command -v mpremote &> /dev/null; then
    TOOL="mpremote"
    echo "✓ 使用 mpremote 工具"
elif command -v ampy &> /dev/null; then
    TOOL="ampy"
    echo "✓ 使用 ampy 工具"
else
    echo "❌ 错误: 未找到部署工具"
    echo ""
    echo "请安装以下工具之一:"
    echo "  pip install mpremote  # 推荐"
    echo "  或"
    echo "  pip install adafruit-ampy"
    exit 1
fi

echo ""
echo "正在上传文件..."
echo ""

# 文件列表
FILES=("main.py" "motor_controller.py" "servo_controller.py")

# 上传文件
for file in "${FILES[@]}"; do
    if [ ! -f "$file" ]; then
        echo "❌ 警告: 文件 $file 不存在，跳过"
        continue
    fi
    
    echo "📤 上传 $file..."
    
    if [ "$TOOL" == "mpremote" ]; then
        mpremote connect "$PORT" cp "$file" : 2>&1
    elif [ "$TOOL" == "ampy" ]; then
        ampy --port "$PORT" put "$file" 2>&1
    fi
    
    if [ $? -eq 0 ]; then
        echo "  ✓ $file 上传成功"
    else
        echo "  ❌ $file 上传失败"
        exit 1
    fi
done

echo ""
echo "=========================================="
echo "✓ 所有文件上传完成！"
echo "=========================================="
echo ""
echo "下一步:"
echo "1. 使用串口工具连接查看输出"
echo "2. 或运行: mpremote connect $PORT run main.py"
echo ""

