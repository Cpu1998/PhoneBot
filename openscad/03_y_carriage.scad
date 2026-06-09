// PhoneBot Y轴滑块 (左右各一个, 连接Y轴光轴和X轴光轴)
// 打印: PLA, 无支撑, 0.2mm层高

$fn = 60;

bearing_od = 15.2;
bearing_len = 25;
block_size = 35;
block_height = 22;

module y_carriage() {
    difference() {
        // 主体
        cube([block_size, block_size, block_height]);
        
        // Y轴光轴孔 (垂直穿过)
        translate([block_size/2, block_size/2, -1])
            cylinder(d=bearing_od, h=block_height + 2);
        
        // X轴光轴孔 (水平穿过)
        translate([-1, block_size/2, block_height/2])
            rotate([0, 90, 0])
                cylinder(d=bearing_od, h=block_size + 2);
        
        // CoreXY 皮带槽 (中间凹槽)
        translate([block_size/2 - 3, -1, block_height/2 - 2])
            cube([6, block_size + 2, 4]);
        
        // 安装螺丝孔 (M3, 四角)
        translate([4, 4, -1]) cylinder(d=3.4, h=block_height + 2);
        translate([block_size - 4, 4, -1]) cylinder(d=3.4, h=block_height + 2);
        translate([4, block_size - 4, -1]) cylinder(d=3.4, h=block_height + 2);
        translate([block_size - 4, block_size - 4, -1]) cylinder(d=3.4, h=block_height + 2);
        
        // 紧固螺丝 (侧边, M3, 固定Y轴光轴)
        translate([block_size/2, 0, block_height/2])
            rotate([-90, 0, 0])
                cylinder(d=3.4, h=6);
    }
}

// 生成一对 (左和右, 右侧是镜像)
y_carriage();
translate([block_size + 10, 0, 0])
    mirror([1, 0, 0])
        y_carriage();
