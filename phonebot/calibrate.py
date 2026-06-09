"""
PhoneBot 坐标标定工具
将摄像头像素坐标映射到物理坐标 (mm)
"""
import json
import time
from config import CALIBRATION_FILE, X_MIN, X_MAX, Y_MIN, Y_MAX
from motion import motion


class Calibrator:
    """
    两点标定法:
    1. 触手移动到左上角 → 用户在视频画面点击对应位置
    2. 触手移动到右下角 → 用户在视频画面点击对应位置
    3. 保存映射关系 → 后续所有操作自动转换
    """

    def __init__(self):
        self.cal_data = None
        self.load()

    def load(self):
        """加载已有标定数据"""
        try:
            with open(CALIBRATION_FILE, 'r') as f:
                self.cal_data = json.load(f)
                print(f"[Calibrate] 已加载标定数据: {self.cal_data}")
        except FileNotFoundError:
            self.cal_data = None

    def save(self):
        """保存标定数据"""
        with open(CALIBRATION_FILE, 'w') as f:
            json.dump(self.cal_data, f, indent=2)
        print(f"[Calibrate] 标定数据已保存到 {CALIBRATION_FILE}")

    def is_calibrated(self):
        """是否已标定"""
        return self.cal_data is not None

    def start_calibration(self):
        """
        开始交互式标定流程
        返回标定步骤信息, 供 Web 端使用
        """
        # 标定点1: 左上角
        p1_mm = {"x": X_MIN + 10, "y": Y_MIN + 10}
        # 标定点2: 右下角
        p2_mm = {"x": X_MAX - 10, "y": Y_MAX - 10}

        return {
            "step": "ready",
            "point1_mm": p1_mm,
            "point2_mm": p2_mm,
            "message": "标定准备就绪。触手将依次移动到两个角点，请在视频画面上点击对应位置。"
        }

    def move_to_point(self, point_num):
        """移动触手到标定点"""
        if point_num == 1:
            x, y = X_MIN + 10, Y_MIN + 10
        elif point_num == 2:
            x, y = X_MAX - 10, Y_MAX - 10
        else:
            return {"error": "无效的标定点编号"}

        motion.move_to(x, y)
        return {
            "step": f"point{point_num}",
            "point_mm": {"x": x, "y": y},
            "message": f"触手已移动到标定点{point_num} ({x}, {y})。请在视频画面上点击触手所在位置。"
        }

    def record_pixel(self, point_num, px, py):
        """记录标定点的像素坐标"""
        if point_num == 1:
            self._p1_px = (px, py)
            return {
                "step": "point1_done",
                "message": f"标定点1已记录: 像素({px}, {py})。继续移动到标定点2。"
            }
        elif point_num == 2:
            self._p2_px = (px, py)
            # 保存标定数据
            self.cal_data = {
                "p1_px": list(self._p1_px),
                "p1_mm": [X_MIN + 10, Y_MIN + 10],
                "p2_px": list(self._p2_px),
                "p2_mm": [X_MAX - 10, Y_MAX - 10]
            }
            self.save()
            return {
                "step": "done",
                "message": f"标定完成! 像素→物理坐标映射已保存。",
                "cal_data": self.cal_data
            }
        return {"error": "无效的标定点编号"}

    def pixel_to_mm(self, px, py, img_width, img_height):
        """
        像素坐标 → 物理坐标 (mm)
        使用归一化坐标 + 线性映射
        """
        if not self.is_calibrated():
            # 未标定时使用默认映射 (全屏幕映射)
            nx = px / img_width
            ny = py / img_height
            x_mm = X_MIN + 10 + nx * (X_MAX - X_MIN - 20)
            y_mm = Y_MIN + 10 + ny * (Y_MAX - Y_MIN - 20)
            return x_mm, y_mm

        d = self.cal_data
        # 归一化像素坐标
        nx = px / img_width
        ny = py / img_height

        # 标定点的归一化像素坐标
        p1_nx = d["p1_px"][0] / img_width
        p1_ny = d["p1_px"][1] / img_height
        p2_nx = d["p2_px"][0] / img_width
        p2_ny = d["p2_px"][1] / img_height

        # 线性插值
        if abs(p2_nx - p1_nx) > 0.001:
            t_x = (nx - p1_nx) / (p2_nx - p1_nx)
        else:
            t_x = 0
        if abs(p2_ny - p1_ny) > 0.001:
            t_y = (ny - p1_ny) / (p2_ny - p1_ny)
        else:
            t_y = 0

        x_mm = d["p1_mm"][0] + t_x * (d["p2_mm"][0] - d["p1_mm"][0])
        y_mm = d["p1_mm"][1] + t_y * (d["p2_mm"][1] - d["p1_mm"][1])

        return x_mm, y_mm

    def get_info(self):
        """获取标定信息"""
        if self.is_calibrated():
            d = self.cal_data
            return {
                "calibrated": True,
                "p1_px": d["p1_px"],
                "p1_mm": d["p1_mm"],
                "p2_px": d["p2_px"],
                "p2_mm": d["p2_mm"]
            }
        return {"calibrated": False}


# 全局单例
calibrator = Calibrator()
