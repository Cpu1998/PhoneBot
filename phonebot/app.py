"""
PhoneBot Flask Web 服务
视频流 + 运动控制 API + 控制面板
"""
import json
import time
from flask import Flask, Response, render_template, request, jsonify
from config import SERVER_HOST, SERVER_PORT
from camera import camera
from motion import motion
from calibrate import calibrator

app = Flask(__name__)

# 标定流程状态
_calib_state = {"step": "idle"}


# ===== 页面路由 =====

@app.route('/')
def index():
    """控制面板主页"""
    return render_template('index.html')


# ===== 视频流 =====

@app.route('/video')
def video_feed():
    """MJPEG 视频流"""
    return Response(
        camera.generate_mjpeg(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/api/snapshot', methods=['POST'])
def snapshot():
    """保存截图"""
    import os
    from datetime import datetime
    snap_dir = "snapshots"
    os.makedirs(snap_dir, exist_ok=True)
    filename = f"{snap_dir}/{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    ok = camera.capture_snapshot(filename)
    if ok:
        return jsonify({"ok": True, "file": filename})
    return jsonify({"ok": False, "error": "摄像头未就绪"}), 503


# ===== 运动控制 API =====

@app.route('/api/tap', methods=['POST'])
def api_tap():
    """点击操作"""
    data = request.get_json(force=True)
    # 支持两种输入: 归一化坐标(0-1) 或 物理坐标(mm)
    img_w, img_h = camera.get_resolution()

    if 'nx' in data and 'ny' in data:
        # 归一化坐标 (来自前端点击)
        px = data['nx'] * img_w
        py = data['ny'] * img_h
        x_mm, y_mm = calibrator.pixel_to_mm(px, py, img_w, img_h)
    elif 'x_mm' in data and 'y_mm' in data:
        # 直接物理坐标
        x_mm, y_mm = data['x_mm'], data['y_mm']
    else:
        return jsonify({"error": "需要 nx,ny 或 x_mm,y_mm"}), 400

    duration = data.get('duration')
    motion.tap(x_mm, y_mm, duration)
    return jsonify({"ok": True, "action": "tap", "x_mm": round(x_mm, 1), "y_mm": round(y_mm, 1)})


@app.route('/api/swipe', methods=['POST'])
def api_swipe():
    """滑动操作"""
    data = request.get_json(force=True)
    img_w, img_h = camera.get_resolution()

    if all(k in data for k in ['nx1', 'ny1', 'nx2', 'ny2']):
        px1, py1 = data['nx1'] * img_w, data['ny1'] * img_h
        px2, py2 = data['nx2'] * img_w, data['ny2'] * img_h
        x1, y1 = calibrator.pixel_to_mm(px1, py1, img_w, img_h)
        x2, y2 = calibrator.pixel_to_mm(px2, py2, img_w, img_h)
    elif all(k in data for k in ['x1_mm', 'y1_mm', 'x2_mm', 'y2_mm']):
        x1, y1 = data['x1_mm'], data['y1_mm']
        x2, y2 = data['x2_mm'], data['y2_mm']
    else:
        return jsonify({"error": "需要 nx1,ny1,nx2,ny2 或 x1_mm,y1_mm,x2_mm,y2_mm"}), 400

    duration = data.get('duration', 0.3)
    motion.swipe(x1, y1, x2, y2, duration)
    return jsonify({
        "ok": True, "action": "swipe",
        "from": {"x": round(x1, 1), "y": round(y1, 1)},
        "to": {"x": round(x2, 1), "y": round(y2, 1)}
    })


@app.route('/api/long_press', methods=['POST'])
def api_long_press():
    """长按操作"""
    data = request.get_json(force=True)
    img_w, img_h = camera.get_resolution()

    if 'nx' in data and 'ny' in data:
        px, py = data['nx'] * img_w, data['ny'] * img_h
        x_mm, y_mm = calibrator.pixel_to_mm(px, py, img_w, img_h)
    elif 'x_mm' in data and 'y_mm' in data:
        x_mm, y_mm = data['x_mm'], data['y_mm']
    else:
        return jsonify({"error": "需要 nx,ny 或 x_mm,y_mm"}), 400

    duration = data.get('duration')
    motion.long_press(x_mm, y_mm, duration)
    return jsonify({"ok": True, "action": "long_press", "x_mm": round(x_mm, 1), "y_mm": round(y_mm, 1)})


@app.route('/api/move', methods=['POST'])
def api_move():
    """移动到指定位置 (不按压)"""
    data = request.get_json(force=True)
    img_w, img_h = camera.get_resolution()

    if 'nx' in data and 'ny' in data:
        px, py = data['nx'] * img_w, data['ny'] * img_h
        x_mm, y_mm = calibrator.pixel_to_mm(px, py, img_w, img_h)
    elif 'x_mm' in data and 'y_mm' in data:
        x_mm, y_mm = data['x_mm'], data['y_mm']
    else:
        return jsonify({"error": "需要 nx,ny 或 x_mm,y_mm"}), 400

    motion.move_to(x_mm, y_mm)
    return jsonify({"ok": True, "action": "move", "x_mm": round(x_mm, 1), "y_mm": round(y_mm, 1)})


# ===== 归零 =====

@app.route('/api/home', methods=['POST'])
def api_home():
    """归零"""
    motion.home()
    return jsonify({"ok": True, "action": "home"})


# ===== 测试 =====

@app.route('/api/test/sweep', methods=['POST'])
def api_test_sweep():
    """测试扫描"""
    motion.test_sweep()
    return jsonify({"ok": True, "action": "test_sweep"})


@app.route('/api/test/tap_grid', methods=['POST'])
def api_test_tap_grid():
    """测试点击网格"""
    data = request.get_json(force=True) or {}
    rows = data.get('rows', 3)
    cols = data.get('cols', 3)
    motion.test_tap_grid(rows, cols)
    return jsonify({"ok": True, "action": "test_tap_grid"})


# ===== 状态 =====

@app.route('/api/status')
def api_status():
    """设备状态"""
    return jsonify({
        "position": motion.get_position(),
        "camera": {
            "resolution": list(camera.get_resolution()),
            "running": camera._running
        },
        "calibration": calibrator.get_info()
    })


# ===== 标定 API =====

@app.route('/api/calibrate/start', methods=['POST'])
def api_calibrate_start():
    """开始标定"""
    info = calibrator.start_calibration()
    _calib_state['step'] = 'ready'
    return jsonify(info)


@app.route('/api/calibrate/move/<int:point_num>', methods=['POST'])
def api_calibrate_move(point_num):
    """移动触手到标定点"""
    result = calibrator.move_to_point(point_num)
    if 'error' not in result:
        _calib_state['step'] = f'point{point_num}'
    return jsonify(result)


@app.route('/api/calibrate/record/<int:point_num>', methods=['POST'])
def api_calibrate_record(point_num):
    """记录标定点的像素坐标"""
    data = request.get_json(force=True)
    result = calibrator.record_pixel(point_num, data['px'], data['py'])
    if result.get('step') == 'done':
        _calib_state['step'] = 'done'
        # 标定完成后归零
        motion.home()
    return jsonify(result)


# ===== 启动 =====

def main():
    """启动服务"""
    print("=" * 50)
    print("  PhoneBot Server 启动中...")
    print("=" * 50)

    # 初始化运动控制
    motion.initialize()

    # 启动摄像头
    camera.start()

    print(f"\n  控制面板: http://localhost:{SERVER_PORT}")
    print(f"  视频流:   http://localhost:{SERVER_PORT}/video")
    print(f"  状态:     http://localhost:{SERVER_PORT}/api/status")
    print()

    try:
        app.run(host=SERVER_HOST, port=SERVER_PORT, debug=False, threaded=True)
    finally:
        camera.stop()
        motion.cleanup()
        print("\nPhoneBot 已停止")


if __name__ == '__main__':
    main()
