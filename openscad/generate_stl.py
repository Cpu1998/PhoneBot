"""
PhoneBot STL 生成器
用纯 Python 生成所有 3D 打印零件的 STL 文件 (ASCII STL)
不需要 OpenSCAD 或任何 CAD 库
"""
import math
import os

STL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl")
os.makedirs(STL_DIR, exist_ok=True)


def vec_sub(a, b):
    return [a[0]-b[0], a[1]-b[1], a[2]-b[2]]

def vec_cross(a, b):
    return [
        a[1]*b[2] - a[2]*b[1],
        a[2]*b[0] - a[0]*b[2],
        a[0]*b[1] - a[1]*b[0]
    ]

def vec_normalize(v):
    l = math.sqrt(sum(x*x for x in v))
    return [x/l for x in v] if l > 0 else [0, 0, 0]


class Mesh:
    """简单的三角网格"""
    def __init__(self):
        self.triangles = []  # [(v0, v1, v2), ...]

    def add_triangle(self, v0, v1, v2):
        self.triangles.append((v0, v1, v2))

    def add_quad(self, v0, v1, v2, v3):
        """添加一个四边形 (两个三角形)"""
        self.add_triangle(v0, v1, v2)
        self.add_triangle(v0, v2, v3)

    def add_box(self, x, y, z, w, h, d):
        """添加一个长方体"""
        # 8 个顶点
        v = [
            [x,   y,   z  ], [x+w, y,   z  ],
            [x+w, y+h, z  ], [x,   y+h, z  ],
            [x,   y,   z+d], [x+w, y,   z+d],
            [x+w, y+h, z+d], [x,   y+h, z+d],
        ]
        # 6 个面
        self.add_quad(v[0], v[3], v[2], v[1])  # 底面
        self.add_quad(v[4], v[5], v[6], v[7])  # 顶面
        self.add_quad(v[0], v[1], v[5], v[4])  # 前面
        self.add_quad(v[2], v[3], v[7], v[6])  # 后面
        self.add_quad(v[0], v[4], v[7], v[3])  # 左面
        self.add_quad(v[1], v[2], v[6], v[5])  # 右面

    def add_cylinder(self, cx, cy, z_start, z_end, radius, segments=32):
        """添加一个圆柱体"""
        pts_top = []
        pts_bot = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            x = cx + radius * math.cos(a)
            y = cy + radius * math.sin(a)
            pts_top.append([x, y, z_end])
            pts_bot.append([x, y, z_start])

        for i in range(segments):
            j = (i + 1) % segments
            # 侧面
            self.add_quad(pts_bot[i], pts_bot[j], pts_top[j], pts_top[i])
            # 底面盖
            self.add_triangle([cx, cy, z_start], pts_bot[j], pts_bot[i])
            # 顶面盖
            self.add_triangle([cx, cy, z_end], pts_top[i], pts_top[j])

    def add_hole_cylinder(self, cx, cy, z_start, z_end, inner_r, outer_r, segments=24):
        """添加一个空心圆柱 (环)"""
        pts_inner_top = []
        pts_inner_bot = []
        pts_outer_top = []
        pts_outer_bot = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            ix = cx + inner_r * math.cos(a)
            iy = cy + inner_r * math.sin(a)
            ox = cx + outer_r * math.cos(a)
            oy = cy + outer_r * math.sin(a)
            pts_inner_top.append([ix, iy, z_end])
            pts_inner_bot.append([ix, iy, z_start])
            pts_outer_top.append([ox, oy, z_end])
            pts_outer_bot.append([ox, oy, z_start])
        for i in range(segments):
            j = (i + 1) % segments
            self.add_quad(pts_outer_bot[i], pts_outer_bot[j], pts_outer_top[j], pts_outer_top[i])
            self.add_quad(pts_inner_bot[i], pts_inner_top[i], pts_inner_top[j], pts_inner_bot[j])
            self.add_quad(pts_inner_top[i], pts_outer_top[i], pts_outer_top[j], pts_inner_top[j])
            self.add_quad(pts_inner_bot[j], pts_outer_bot[j], pts_outer_bot[i], pts_inner_bot[i])

    def save_stl(self, filename):
        """保存为 ASCII STL"""
        filepath = os.path.join(STL_DIR, filename)
        with open(filepath, 'w') as f:
            f.write("solid phonebot\n")
            for v0, v1, v2 in self.triangles:
                n = vec_normalize(vec_cross(vec_sub(v1, v0), vec_sub(v2, v0)))
                f.write(f"  facet normal {n[0]:.6f} {n[1]:.6f} {n[2]:.6f}\n")
                f.write("    outer loop\n")
                f.write(f"      vertex {v0[0]:.4f} {v0[1]:.4f} {v0[2]:.4f}\n")
                f.write(f"      vertex {v1[0]:.4f} {v1[1]:.4f} {v1[2]:.4f}\n")
                f.write(f"      vertex {v2[0]:.4f} {v2[1]:.4f} {v2[2]:.4f}\n")
                f.write("    endloop\n")
                f.write("  endfacet\n")
            f.write("endsolid phonebot\n")
        print(f"  ✓ {filename} ({len(self.triangles)} triangles)")
        return filepath


# ===== 零件生成 =====

def gen_base_plate():
    """01 底板框架"""
    m = Mesh()
    L, W, T = 200, 180, 4
    # 底板
    m.add_box(0, 0, 0, L, W, T)
    # 4个光轴固定座
    for x, y in [(10, 15), (10, 165), (190, 15), (190, 165)]:
        m.add_cylinder(x, y, 0, 20, 6, 24)
        m.add_cylinder(x, y, 0, 20, 4.1, 24)  # 内孔 (subtract approx)
    # 手机挡板
    m.add_box(55, 10, 0, 90, 3, 15)
    # 电机座
    for x, y in [(5, 5), (175, 5)]:
        m.add_box(x, y, 0, 28, 28, 6)
    return m.save_stl("01_base_plate.stl")


def gen_x_carriage():
    """02 X轴滑块"""
    m = Mesh()
    m.add_box(-20, -12.5, 0, 40, 25, 30)
    # 轴承孔区域 (两个圆孔标记)
    for dx in [-10, 10]:
        m.add_cylinder(dx, 0, 3, 28, 7.6, 24)
    # 舵机槽
    m.add_box(-12, -6.5, 8, 24, 13, 20)
    # 笔杆孔
    m.add_cylinder(0, 0, -2, 32, 3.25, 16)
    # 皮带夹
    m.add_box(-25, -3, 5, 5, 6, 15)
    m.add_box(20, -3, 5, 5, 6, 15)
    return m.save_stl("02_x_carriage.stl")


def gen_y_carriage():
    """03 Y轴滑块"""
    m = Mesh()
    S = 35
    m.add_box(0, 0, 0, S, S, 22)
    # Y轴光轴孔 (垂直)
    m.add_cylinder(S/2, S/2, -1, 23, 7.6, 24)
    # X轴光轴孔 (水平)
    m.add_cylinder(-1, S/2, 11, S+2, 7.6, 24)
    return m.save_stl("03_y_carriage.stl")


def gen_phone_clamp():
    """04 手机夹具"""
    m = Mesh()
    m.add_box(0, 0, 0, 50, 15, 4)
    m.add_box(42, 0, 0, 8, 8, 15)
    # 加强筋
    m.add_box(39, 0, 4, 3, 8, 8)
    return m.save_stl("04_phone_clamp.stl")


def gen_camera_mount():
    """05 摄像头支架"""
    m = Mesh()
    # 底座
    m.add_box(0, 0, 0, 40, 30, 5)
    # 支柱
    m.add_box(30, 0, 5, 10, 30, 55)
    # 托臂 (倾斜约25度)
    for i in range(50):
        x = 30 - i * 0.9
        z = 60 + i * 0.47
        m.add_box(x, 5, z, 1, 20, 3)
    # 镜头孔标记
    m.add_cylinder(22.5, 15, 80, 85, 7, 20)
    return m.save_stl("05_camera_mount.stl")


def gen_pen_holder():
    """06 笔夹"""
    m = Mesh()
    m.add_cylinder(0, 0, 0, 20, 6, 20)
    m.add_box(-4, -6, 0, 8, 12, 3)
    m.add_cylinder(0, 0, -1, 22, 3, 16)
    return m.save_stl("06_pen_holder.stl")


if __name__ == "__main__":
    print("PhoneBot STL 生成器")
    print(f"输出目录: {STL_DIR}\n")
    gen_base_plate()
    gen_x_carriage()
    gen_y_carriage()
    gen_phone_clamp()
    gen_camera_mount()
    gen_pen_holder()
    print(f"\n✅ 全部完成! STL 文件在 {STL_DIR}/")
    print("⚠️  注意: 这些是简化模型，建议安装 OpenSCAD 后从 .scad 文件导出精确 STL")
