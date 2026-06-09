// PhoneBot X轴滑块 (安装直线轴承 + Z轴舵机支架)
// 沿X轴导轨滑动, 下方安装Z轴舵机
// 打印: PLA, 需要支撑 (底部轴承孔区域), 0.2mm层高

$fn = 60;

bearing_od = 15.2;    // LM8UU 外径 + 0.2间隙
bearing_len = 25;     // LM8UU 长度
block_width = 40;
block_height = 30;
block_depth = 25;     // 前后厚度

servo_width = 23.5;   // SG90 宽度
servo_depth = 12.5;   // SG90 厚度
servo_height = 23;    // SG90 高度
pen_mount_d = 6.5;    // 笔杆直径

difference() {
    union() {
        // 主体
        translate([-block_width/2, -block_depth/2, 0])
            cube([block_width, block_depth, block_height]);
        
        // 皮带夹 (左右各一个, 用于固定GT2皮带)
        // 左侧
        translate([-block_width/2 - 5, -3, 5])
            cube([5, 6, 15]);
        // 右侧
        translate([block_width/2, -3, 5])
            cube([5, 6, 15]);
    }
    
    // 直线轴承孔 (两个, X轴导轨穿过)
    translate([-10, 0, bearing_len/2 + 3])
        rotate([0, 90, 0])
            cylinder(d=bearing_od, h=bearing_len + 2, center=true);
    translate([10, 0, bearing_len/2 + 3])
        rotate([0, 90, 0])
            cylinder(d=bearing_od, h=bearing_len + 2, center=true);
    
    // 舵机安装槽 (底部)
    translate([-servo_width/2 - 0.5, -servo_depth/2 - 0.5, block_height - servo_height - 2])
        cube([servo_width + 1, servo_depth + 1, servo_height + 3]);
    
    // 舵机螺丝孔 (M2)
    translate([-servo_width/2 + 2, 0, block_height - 5])
        cylinder(d=2.2, h=10);
    translate([servo_width/2 - 2, 0, block_height - 5])
        cylinder(d=2.2, h=10);
    
    // 笔杆安装孔 (舵机臂下方)
    translate([0, 0, -2])
        cylinder(d=pen_mount_d, h=block_height + 4);
    
    // 皮带夹紧螺丝孔 (M3)
    translate([-block_width/2 - 2.5, 0, 12])
        rotate([0, 90, 0])
            cylinder(d=3.4, h=8);
    translate([block_width/2 + 2.5, 0, 12])
        rotate([0, 90, 0])
            cylinder(d=3.4, h=8);
    
    // Y轴导轨连接孔 (两侧, M3)
    translate([0, -block_depth/2 + 3, 8])
        rotate([-90, 0, 0])
            cylinder(d=3.4, h=8);
    translate([0, -block_depth/2 + 3, 18])
        rotate([-90, 0, 0])
            cylinder(d=3.4, h=8);
}
