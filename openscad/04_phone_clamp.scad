// PhoneBot 手机夹具 — 可调节宽度
// 左右挡板各一个, 通过螺丝固定到底板滑槽
// 支持 65-80mm 宽度手机
// 打印: PLA, 无支撑, 0.2mm层高

$fn = 60;

clamp_height = 15;
clamp_width = 8;
clamp_length = 30;     // 夹持臂长度
base_length = 50;      // 底座长度
base_width = 15;       // 底座宽度
base_height = 4;

// 导电硅胶垫槽
pad_width = 6;
pad_depth = 2;

module phone_clamp() {
    difference() {
        union() {
            // 底座
            cube([base_length, base_width, base_height]);
            
            // 夹持臂 (L形)
            translate([base_length - clamp_width, 0, 0])
                cube([clamp_width, clamp_width, clamp_height + base_height]);
            
            // 加强筋
            translate([base_length - clamp_width - 3, 0, base_height])
                cube([3, clamp_width, 8]);
        }
        
        // 导电硅胶垫安装槽 (夹持臂内侧)
        translate([base_length - clamp_width + 1.5, 1.5, base_height + 3])
            cube([pad_width, pad_depth, clamp_height - 3]);
        
        // 底座安装孔 (长条形, 允许滑动调节)
        translate([10, base_width/2, -1])
            hull() {
                cylinder(d=3.4, h=base_height + 2);
                translate([20, 0, 0])
                    cylinder(d=3.4, h=base_height + 2);
            }
        
        // 夹持臂弹簧孔 (可选, 用于安装弹簧增加弹性)
        translate([base_length - clamp_width/2, base_width + 1, clamp_height/2 + base_height])
            rotate([-90, 0, 0])
                cylinder(d=2.2, h=5);
    }
}

phone_clamp();
