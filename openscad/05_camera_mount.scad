// PhoneBot 摄像头支架
// 可调角度 (15-45度), USB摄像头俯视手机屏幕
// 打印: PLA, 需要支撑 (转轴区域), 0.2mm层高

$fn = 60;

mount_width = 30;
base_length = 40;
base_width = mount_width;
base_height = 5;

camera_holder_length = 60;  // 摄像头托臂长度
camera_holder_width = mount_width;
camera_diameter = 14;       // USB摄像头镜头座直径 (罗技C270约14mm)

pillar_height = 60;
pillar_width = 10;

module camera_mount() {
    // 底座
    difference() {
        cube([base_length, base_width, base_height]);
        // 安装孔
        translate([8, base_width/2, -1]) cylinder(d=3.4, h=base_height + 2);
        translate([base_length - 8, base_width/2, -1]) cylinder(d=3.4, h=base_height + 2);
    }
    
    // 支柱 (后方)
    translate([base_length - pillar_width, 0, base_height])
        cube([pillar_width, base_width, pillar_height]);
    
    // 转轴孔
    translate([base_length - pillar_width/2, -2, pillar_height + base_height])
        rotate([-90, 0, 0])
            cylinder(d=4.2, h=base_width + 4);
    
    // 摄像头托臂 (可旋转)
    translate([base_length - pillar_width/2, base_width/2, pillar_height + base_height])
        rotate([0, 0, 0])  // 调整此角度改变俯视角度, 推荐 -25度
        translate([0, 0, 0]) {
            // 托臂
            difference() {
                translate([-camera_holder_length, -camera_holder_width/2, 0])
                    cube([camera_holder_length, camera_holder_width, 5]);
                
                // 摄像头安装孔 (镜头朝下)
                translate([-camera_holder_length + 15, 0, -1])
                    cylinder(d=camera_diameter, h=7);
                
                // USB线走线槽
                translate([-camera_holder_length + 25, -camera_holder_width/2 + 2, 3])
                    cube([40, 6, 3]);
            }
        }
}

camera_mount();
