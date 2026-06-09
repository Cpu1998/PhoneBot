# PhoneBot 配置文件

# ===== GPIO 引脚定义 =====
# 28BYJ-48 电机 A (CoreXY: X+Y方向)
GPIO_A_IN1 = 17
GPIO_A_IN2 = 27
GPIO_A_IN3 = 22
GPIO_A_IN4 = 10
# 28BYJ-48 电机 B (CoreXY: X-Y方向)
GPIO_B_IN1 = 9
GPIO_B_IN2 = 11
GPIO_B_IN3 = 5
GPIO_B_IN4 = 6
# Z轴舵机
GPIO_Z_SERVO = 18

# ===== 步进电机参数 =====
# 28BYJ-48: 内部减速比 1:64, 半步 4096步/圈
# GT2皮带 16齿滑轮: 每圈 16 * 2mm = 32mm
# 每mm步数 = 4096 / 32 = 128
STEPS_PER_MM = 128
STEP_DELAY_US = 800    # 步进脉冲间隔(微秒), 越小越快, 最小约600

# ===== 运动范围 (mm) =====
X_MIN = 0
X_MAX = 100            # X轴行程 100mm
Y_MIN = 0
Y_MAX = 180            # Y轴行程 180mm

# ===== Z轴舵机参数 =====
SERVO_UP_ANGLE = 90    # 抬起角度
SERVO_DOWN_ANGLE = 60  # 按下角度 (值越小压越低, 需标定)
SERVO_PRESS_DELAY = 0.05  # 舵机到位等待时间(秒)

# ===== 操作参数 =====
TAP_DURATION = 0.10        # 点击持续时间(秒)
LONG_PRESS_DURATION = 0.80 # 长按持续时间(秒)
SWIPE_STEPS = 60           # 滑动插值步数
SWIPE_STEP_DELAY = 0.005   # 滑动每步间隔(秒)

# ===== 摄像头参数 =====
CAMERA_INDEX = 0           # /dev/video0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
MJPEG_QUALITY = 80         # JPEG压缩质量(1-100)

# ===== 服务器参数 =====
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5000

# ===== 标定参数 (标定后自动保存) =====
# 四角标定: 像素坐标(px,py) → 物理坐标(mm)
CALIBRATION_FILE = "calibration.json"

# 默认标定值(需通过 calibrate.py 重新标定)
# 左上角 (像素 → 物理mm)
CAL_TOP_LEFT_PX = [0, 0]
CAL_TOP_LEFT_MM = [15, 15]
# 右下角 (像素 → 物理mm)
CAL_BOTTOM_RIGHT_PX = [1280, 720]
CAL_BOTTOM_RIGHT_MM = [85, 160]
