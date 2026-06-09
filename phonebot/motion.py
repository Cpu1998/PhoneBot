"""
PhoneBot 运动控制器
控制 CoreXY 皮带驱动 (28BYJ-48 + ULN2003) + Z轴舵机按压

28BYJ-48 步进电机: 四相五线, 半步模式 4096步/圈
ULN2003 驱动板: IN1-IN4 四线控制
CoreXY 运动学: 电机A = X+Y, 电机B = X-Y
"""
import time
import threading
import RPi.GPIO as GPIO
from config import (
    GPIO_A_IN1, GPIO_A_IN2, GPIO_A_IN3, GPIO_A_IN4,
    GPIO_B_IN1, GPIO_B_IN2, GPIO_B_IN3, GPIO_B_IN4,
    GPIO_Z_SERVO,
    STEPS_PER_MM, STEP_DELAY_US,
    X_MIN, X_MAX, Y_MIN, Y_MAX,
    SERVO_UP_ANGLE, SERVO_DOWN_ANGLE, SERVO_PRESS_DELAY,
    TAP_DURATION, LONG_PRESS_DURATION, SWIPE_STEPS, SWIPE_STEP_DELAY
)

# 半步模式 8 拍序列 (28BYJ-48)
HALF_STEP_SEQ = [
    [1, 0, 0, 0],
    [1, 1, 0, 0],
    [0, 1, 0, 0],
    [0, 1, 1, 0],
    [0, 0, 1, 0],
    [0, 0, 1, 1],
    [0, 0, 0, 1],
    [1, 0, 0, 1],
]


class StepperMotor:
    """28BYJ-48 步进电机控制 (通过 ULN2003)"""

    def __init__(self, in1, in2, in3, in4):
        self.pins = [in1, in2, in3, in4]
        self.step_index = 0

    def setup(self):
        """初始化 GPIO"""
        for pin in self.pins:
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, GPIO.LOW)

    def step_forward(self, steps=1):
        """正转指定步数"""
        for _ in range(steps):
            self.step_index = (self.step_index + 1) % 8
            self._apply_step()
            time.sleep(STEP_DELAY_US / 1e6)

    def step_backward(self, steps=1):
        """反转指定步数"""
        for _ in range(steps):
            self.step_index = (self.step_index - 1) % 8
            self._apply_step()
            time.sleep(STEP_DELAY_US / 1e6)

    def release(self):
        """释放电机 (断电, 减少发热)"""
        for pin in self.pins:
            GPIO.output(pin, GPIO.LOW)

    def _apply_step(self):
        """应用当前步序"""
        seq = HALF_STEP_SEQ[self.step_index]
        for pin, val in zip(self.pins, seq):
            GPIO.output(pin, val)


class MotionController:
    """CoreXY 运动控制器 + Z轴舵机"""

    def __init__(self):
        self._lock = threading.Lock()
        self.current_x = 0.0
        self.current_y = 0.0
        self._initialized = False
        self._servo_pwm = None
        self._motor_a = None  # CoreXY 电机A (X+Y)
        self._motor_b = None  # CoreXY 电机B (X-Y)

    def initialize(self):
        """初始化 GPIO 和电机"""
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)

        # 初始化两个步进电机
        self._motor_a = StepperMotor(GPIO_A_IN1, GPIO_A_IN2, GPIO_A_IN3, GPIO_A_IN4)
        self._motor_b = StepperMotor(GPIO_B_IN1, GPIO_B_IN2, GPIO_B_IN3, GPIO_B_IN4)
        self._motor_a.setup()
        self._motor_b.setup()

        # 初始化舵机
        GPIO.setup(GPIO_Z_SERVO, GPIO.OUT)
        self._servo_pwm = GPIO.PWM(GPIO_Z_SERVO, 50)
        self._servo_pwm.start(0)
        self._pen_up()

        self._initialized = True
        print("[Motion] 初始化完成")
        print(f"  电机A: IN1={GPIO_A_IN1}, IN2={GPIO_A_IN2}, IN3={GPIO_A_IN3}, IN4={GPIO_A_IN4}")
        print(f"  电机B: IN1={GPIO_B_IN1}, IN2={GPIO_B_IN2}, IN3={GPIO_B_IN3}, IN4={GPIO_B_IN4}")
        print(f"  舵机:  GPIO={GPIO_Z_SERVO}")

    def cleanup(self):
        """清理 GPIO"""
        if self._servo_pwm:
            self._pen_up()
            self._servo_pwm.stop()
        if self._motor_a:
            self._motor_a.release()
        if self._motor_b:
            self._motor_b.release()
        GPIO.cleanup()
        print("[Motion] GPIO 已清理")

    # ===== 内部方法 =====

    def _pen_up(self):
        self._set_servo_angle(SERVO_UP_ANGLE)

    def _pen_down(self):
        self._set_servo_angle(SERVO_DOWN_ANGLE)

    def _set_servo_angle(self, angle):
        if self._servo_pwm is None:
            return
        duty = angle / 18.0 + 2.5
        self._servo_pwm.ChangeDutyCycle(duty)
        time.sleep(SERVO_PRESS_DELAY)

    def _corexy_step(self, steps_a, steps_b):
        """
        CoreXY 运动学 + 同步执行
        steps_a: 电机A步数 (>0正转, <0反转)
        steps_b: 电机B步数
        两个电机交替步进实现近似同步
        """
        dir_a = 1 if steps_a >= 0 else -1
        dir_b = 1 if steps_b >= 0 else -1
        abs_a = abs(steps_a)
        abs_b = abs(steps_b)
        total = max(abs_a, abs_b)

        if total == 0:
            return

        ia, ib = 0, 0
        for _ in range(total * 2):
            # 电机A步进
            if ia < abs_a:
                # 按比例决定是否这一拍步进A
                if (ia * total) <= (ib * abs_a) or ib >= abs_b:
                    if dir_a > 0:
                        self._motor_a.step_forward(1)
                    else:
                        self._motor_a.step_backward(1)
                    ia += 1
                    continue
            # 电机B步进
            if ib < abs_b:
                if dir_b > 0:
                    self._motor_b.step_forward(1)
                else:
                    self._motor_b.step_backward(1)
                ib += 1

    def _move_to(self, x_mm, y_mm):
        """移动到绝对坐标 (内部, 不加锁)"""
        x_mm = max(X_MIN, min(X_MAX, x_mm))
        y_mm = max(Y_MIN, min(Y_MAX, y_mm))

        dx = x_mm - self.current_x
        dy = y_mm - self.current_y

        if abs(dx) < 0.1 and abs(dy) < 0.1:
            return

        # CoreXY: 电机A步数 = (dx + dy) * 步数/mm
        #          电机B步数 = (dx - dy) * 步数/mm
        steps_a = int((dx + dy) * STEPS_PER_MM)
        steps_b = int((dx - dy) * STEPS_PER_MM)

        self._corexy_step(steps_a, steps_b)
        self.current_x = x_mm
        self.current_y = y_mm

    # ===== 公共 API =====

    def home(self):
        """归零"""
        with self._lock:
            self._pen_up()
            self._move_to(0, 0)
            # 释放电机减少发热
            self._motor_a.release()
            self._motor_b.release()
            print("[Motion] 归零完成")

    def move_to(self, x_mm, y_mm):
        """移动到指定坐标 (mm)"""
        with self._lock:
            self._pen_up()
            self._move_to(x_mm, y_mm)
            self._motor_a.release()
            self._motor_b.release()
            print(f"[Motion] 移动到 ({x_mm:.1f}, {y_mm:.1f})")

    def tap(self, x_mm, y_mm, duration=None):
        """点击"""
        if duration is None:
            duration = TAP_DURATION
        with self._lock:
            self._move_to(x_mm, y_mm)
            self._pen_down()
            time.sleep(duration)
            self._pen_up()
            self._motor_a.release()
            self._motor_b.release()
            print(f"[Motion] 点击 ({x_mm:.1f}, {y_mm:.1f})")

    def long_press(self, x_mm, y_mm, duration=None):
        """长按"""
        if duration is None:
            duration = LONG_PRESS_DURATION
        with self._lock:
            self._move_to(x_mm, y_mm)
            self._pen_down()
            time.sleep(duration)
            self._pen_up()
            self._motor_a.release()
            self._motor_b.release()
            print(f"[Motion] 长按 ({x_mm:.1f}, {y_mm:.1f}), {duration:.1f}s")

    def swipe(self, x1_mm, y1_mm, x2_mm, y2_mm, duration=0.3):
        """滑动"""
        with self._lock:
            self._move_to(x1_mm, y1_mm)
            self._pen_down()
            time.sleep(0.05)

            step_delay = duration / SWIPE_STEPS
            for i in range(1, SWIPE_STEPS + 1):
                t = i / SWIPE_STEPS
                x = x1_mm + (x2_mm - x1_mm) * t
                y = y1_mm + (y2_mm - y1_mm) * t
                dx = x - self.current_x
                dy = y - self.current_y
                steps_a = int((dx + dy) * STEPS_PER_MM)
                steps_b = int((dx - dy) * STEPS_PER_MM)
                self._corexy_step(steps_a, steps_b)
                self.current_x = x
                self.current_y = y
                time.sleep(step_delay)

            self._pen_up()
            self._motor_a.release()
            self._motor_b.release()
            print(f"[Motion] 滑动 ({x1_mm:.1f},{y1_mm:.1f}) → ({x2_mm:.1f},{y2_mm:.1f})")

    def get_position(self):
        return {"x": round(self.current_x, 1), "y": round(self.current_y, 1)}

    def test_sweep(self):
        """测试扫描 — 空走矩形框"""
        with self._lock:
            print("[Motion] 开始测试扫描...")
            self._pen_up()
            corners = [
                (X_MIN + 5, Y_MIN + 5),
                (X_MAX - 5, Y_MIN + 5),
                (X_MAX - 5, Y_MAX - 5),
                (X_MIN + 5, Y_MAX - 5),
                (X_MIN + 5, Y_MIN + 5),
            ]
            for cx, cy in corners:
                self._move_to(cx, cy)
                time.sleep(0.3)
            self._motor_a.release()
            self._motor_b.release()
            print("[Motion] 测试扫描完成")

    def test_tap_grid(self, rows=3, cols=3):
        """测试点击网格"""
        with self._lock:
            print(f"[Motion] 测试 {rows}x{cols} 点击网格...")
            x_start, x_end = 20, 80
            y_start, y_end = 20, 160

            for r in range(rows):
                for c in range(cols):
                    x = x_start + (x_end - x_start) * c / max(cols - 1, 1)
                    y = y_start + (y_end - y_start) * r / max(rows - 1, 1)
                    self._move_to(x, y)
                    self._pen_down()
                    time.sleep(0.1)
                    self._pen_up()
                    time.sleep(0.3)

            self._move_to(0, 0)
            self._motor_a.release()
            self._motor_b.release()
            print("[Motion] 点击网格测试完成")


# 全局单例
motion = MotionController()
