// PhoneBot 笔夹 — 固定导电笔头到舵机臂
// 打印: PLA, 无支撑, 0.2mm层高

$fn = 60;

pen_diameter = 6;      // 笔杆直径
holder_height = 20;
holder_od = 12;        // 夹持座外径
servo_arm_width = 8;   // SG90舵机臂宽度
servo_arm_thickness = 3;

module pen_holder() {
    difference() {
        union() {
            // 笔杆夹持座
            cylinder(d=holder_od, h=holder_height);
            
            // 舵机臂连接板
            translate([-servo_arm_width/2, -holder_od/2 - 1, 0])
                cube([servo_arm_width, holder_od + 2, servo_arm_thickness]);
        }
        
        // 笔杆孔 (通孔)
        translate([0, 0, -1])
            cylinder(d=pen_diameter, h=holder_height + 2);
        
        // 紧固螺丝孔 (M2, 侧面锁紧笔杆)
        translate([holder_od/2 + 1, 0, holder_height/2])
            rotate([0, 90, 0])
                cylinder(d=2.2, h=6);
        
        // 舵机臂螺丝孔 (M2)
        translate([-2, 0, -1])
            cylinder(d=2.2, h=servo_arm_thickness + 2);
        translate([2, 0, -1])
            cylinder(d=2.2, h=servo_arm_thickness + 2);
    }
}

pen_holder();
