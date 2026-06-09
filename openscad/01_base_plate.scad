// PhoneBot 底板框架
// 尺寸: 200mm x 180mm, 带导轨安装孔和电机支架安装位
// 打印: PLA, 无支撑, 0.2mm层高

$fn = 60;

// ===== 参数 =====
base_length = 200;      // X方向 (长)
base_width = 180;       // Y方向 (宽)
base_thickness = 4;     // 底板厚度
wall_height = 20;       // 侧壁高度
wall_thickness = 4;     // 侧壁厚度
rod_diameter = 8.2;     // 光轴孔径 (8mm光轴+0.2间隙)
rod_mount_diameter = 12;// 光轴固定座安装孔
corner_radius = 5;

// 手机放置区域
phone_area_x = 90;      // 手机区域宽度
phone_area_y = 165;     // 手机区域长度
phone_offset_x = 55;    // 手机区域X偏移 (居中)
phone_offset_y = 10;    // 手机区域Y偏移

difference() {
    union() {
        // 底板 (圆角)
        hull() {
            translate([corner_radius, corner_radius, 0])
                cylinder(r=corner_radius, h=base_thickness);
            translate([base_length - corner_radius, corner_radius, 0])
                cylinder(r=corner_radius, h=base_thickness);
            translate([corner_radius, base_width - corner_radius, 0])
                cylinder(r=corner_radius, h=base_thickness);
            translate([base_length - corner_radius, base_width - corner_radius, 0])
                cylinder(r=corner_radius, h=base_thickness);
        }
        
        // Y轴导轨安装座 (左右各两个)
        // 左侧
        translate([10, 15, 0]) rod_mount();
        translate([10, 165, 0]) rod_mount();
        // 右侧
        translate([190, 15, 0]) rod_mount();
        translate([190, 165, 0]) rod_mount();
        
        // 手机挡板安装槽 (底部固定挡板)
        translate([phone_offset_x, phone_offset_y, 0])
            cube([phone_area_x, 3, wall_height]);
        
        // 电机支架安装位 (左下 + 右下)
        translate([5, 5, 0]) motor_mount_base();
        translate([175, 5, 0]) motor_mount_base();
    }
    
    // 手机放置区域凹槽 (深1mm, 放防滑垫)
    translate([phone_offset_x + 2, phone_offset_y + 5, base_thickness - 1])
        cube([phone_area_x - 4, phone_area_y - 8, 1.5]);
    
    // 螺丝安装孔 (四角 M3)
    translate([8, 8, -1]) cylinder(d=3.4, h=base_thickness + 2);
    translate([base_length - 8, 8, -1]) cylinder(d=3.4, h=base_thickness + 2);
    translate([8, base_width - 8, -1]) cylinder(d=3.4, h=base_thickness + 2);
    translate([base_length - 8, base_width - 8, -1]) cylinder(d=3.4, h=base_thickness + 2);
    
    // 摄像头支架安装孔 (顶部居中)
    translate([base_length/2 - 15, base_width - 15, -1]) cylinder(d=3.4, h=base_thickness + 2);
    translate([base_length/2 + 15, base_width - 15, -1]) cylinder(d=3.4, h=base_thickness + 2);
}

// ===== 模块 =====
module rod_mount() {
    difference() {
        cylinder(d=rod_mount_diameter, h=wall_height);
        // 光轴孔
        translate([0, 0, -1]) cylinder(d=rod_diameter, h=wall_height + 2);
        // 侧边紧固螺丝孔 (M3)
        rotate([0, 0, 45])
            translate([rod_mount_diameter/2 + 1, 0, wall_height/2])
                rotate([0, 90, 0])
                    cylinder(d=3.4, h=6);
    }
}

module motor_mount_base() {
    // 28BYJ-48 电机安装底座
    cube([28, 28, 6]);
    // 安装孔
    translate([7, 7, -1]) cylinder(d=3.4, h=8);
    translate([21, 7, -1]) cylinder(d=3.4, h=8);
    translate([7, 21, -1]) cylinder(d=3.4, h=8);
    translate([21, 21, -1]) cylinder(d=3.4, h=8);
    // 电机中心孔
    translate([14, 14, -1]) cylinder(d=10, h=8);
}
