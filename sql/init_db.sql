-- ========================================
-- 粮库物资管理系统 - 数据库初始化脚本
-- 数据库：MySQL
-- ========================================

CREATE DATABASE IF NOT EXISTS grain_depot
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE grain_depot;

-- 1. 粮食入库记录表
CREATE TABLE IF NOT EXISTS grain_in (
    id INT PRIMARY KEY AUTO_INCREMENT,
    grain_type VARCHAR(50) NOT NULL,
    quantity DOUBLE NOT NULL,
    source VARCHAR(100),
    warehouse_no VARCHAR(20),
    moisture DOUBLE,
    impurity DOUBLE,
    operator VARCHAR(50),
    in_date DATE NOT NULL,
    remark TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. 粮食出库记录表
CREATE TABLE IF NOT EXISTS grain_out (
    id INT PRIMARY KEY AUTO_INCREMENT,
    grain_type VARCHAR(50) NOT NULL,
    quantity DOUBLE NOT NULL,
    destination VARCHAR(100),
    warehouse_no VARCHAR(20),
    operator VARCHAR(50),
    out_date DATE NOT NULL,
    remark TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. 物资台账表
CREATE TABLE IF NOT EXISTS material (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    spec VARCHAR(100),
    quantity INT NOT NULL DEFAULT 0,
    location VARCHAR(100),
    status VARCHAR(20) DEFAULT '正常',
    safe_stock INT DEFAULT 10,
    remark TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. 物资变动记录表
CREATE TABLE IF NOT EXISTS material_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    material_id INT NOT NULL,
    type VARCHAR(20) NOT NULL,
    quantity INT NOT NULL,
    operator VARCHAR(50),
    change_date DATE NOT NULL,
    remark TEXT,
    FOREIGN KEY (material_id) REFERENCES material(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. 仓号库点表
CREATE TABLE IF NOT EXISTS warehouse (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(20) NOT NULL UNIQUE,
    location VARCHAR(100),
    remark VARCHAR(200)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. 仓房环境监测记录表
CREATE TABLE IF NOT EXISTS environment_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    warehouse_no VARCHAR(20) NOT NULL,
    temperature DOUBLE,
    humidity DOUBLE,
    record_time DATETIME NOT NULL,
    is_alert TINYINT DEFAULT 0,
    remark TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ========================================
-- 插入测试数据
-- ========================================

INSERT INTO warehouse (name, location, remark) VALUES
('A-01', 'A区1号仓', ''),
('A-02', 'A区2号仓', ''),
('A-03', 'A区3号仓', ''),
('B-01', 'B区1号仓', ''),
('B-02', 'B区2号仓', ''),
('B-03', 'B区3号仓', ''),
('C-01', 'C区1号仓', ''),
('C-02', 'C区2号仓', '');

INSERT INTO grain_in (grain_type, quantity, source, warehouse_no, moisture, impurity, operator, in_date, remark) VALUES
('玉米', 500.00, '黑龙江省齐齐哈尔市', 'A-01', 14.2, 1.0, '张三', '2025-10-15', '新粮入库'),
('水稻', 320.00, '吉林省吉林市', 'B-02', 14.5, 0.8, '李四', '2025-10-18', '轮换入库'),
('大豆', 150.00, '内蒙古通辽市', 'C-01', 12.0, 0.5, '王五', '2025-11-01', '储备入库'),
('小麦', 420.00, '河南省周口市', 'A-02', 12.8, 0.6, '赵六', '2025-11-05', '新粮入库'),
('玉米', 200.00, '吉林省四平市', 'A-01', 13.8, 1.2, '张三', '2025-11-10', '追加入库');

INSERT INTO grain_out (grain_type, quantity, destination, warehouse_no, operator, out_date, remark) VALUES
('玉米', 100.00, '吉林饲料厂', 'A-01', '张三', '2025-11-20', '轮换出库'),
('水稻', 80.00, '长春大米加工厂', 'B-02', '李四', '2025-11-25', '轮换出库');

INSERT INTO material (name, spec, quantity, location, status, safe_stock, remark) VALUES
('测温探杆', 'TC-2000 3m', 50, '器材库-A区', '正常', 10, '粮情检测专用'),
('通风机', '4-72-6C', 8, '设备库-B区', '正常', 2, '离心式'),
('熏蒸药剂', '磷化铝 1kg/瓶', 200, '药剂库-专柜', '正常', 50, '需双人双锁管理'),
('输送机', 'DSY-650 15m', 3, '设备库-C区', '正常', 1, '移动式皮带输送'),
('水分检测仪', 'LDS-1H', 12, '器材库-A区', '正常', 3, '手持式'),
('防毒面具', '3M 6800', 15, '器材库-劳保区', '维修', 10, '需更换滤毒盒'),
('灭火器', 'MFZ/ABC8', 40, '各仓门口', '正常', 20, '干粉灭火器');

INSERT INTO material_log (material_id, type, quantity, operator, change_date, remark) VALUES
(1, '入库', 50, '赵六', '2025-10-20', '新采购入库'),
(2, '领用', 1, '张三', '2025-11-01', '用于A-01仓通风'),
(3, '领用', 10, '李四', '2025-11-05', 'B-02仓熏蒸'),
(5, '领用', 2, '王五', '2025-11-15', '日常粮情检测'),
(6, '报废', 2, '赵六', '2025-11-20', '滤毒盒过期，报废处理');

INSERT INTO environment_log (warehouse_no, temperature, humidity, record_time, is_alert, remark) VALUES
('A-01', 18.5, 55.0, '2025-11-01 08:00:00', 0, '正常'),
('A-01', 19.2, 56.0, '2025-11-01 12:00:00', 0, '正常'),
('A-01', 22.0, 58.0, '2025-11-01 16:00:00', 0, '正常'),
('B-02', 17.0, 52.0, '2025-11-01 08:00:00', 0, '正常'),
('B-02', 26.5, 68.0, '2025-11-01 12:00:00', 1, '温度偏高预警'),
('C-01', 15.0, 48.0, '2025-11-01 08:00:00', 0, '正常');
