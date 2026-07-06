-- 使用数据库（请根据实际情况修改数据库名）
CREATE DATABASE IF NOT EXISTS `club_management` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `club_management`;

-- 1. 用户表（已移除 last_login 字段）
CREATE TABLE `user` (
    `user_id` INT NOT NULL AUTO_INCREMENT COMMENT '用户ID',
    `student_id` VARCHAR(20) NOT NULL COMMENT '学号',
    `username` VARCHAR(50) NOT NULL COMMENT '用户名',
    `password` VARCHAR(128) NOT NULL COMMENT '密码（哈希存储）',
    `real_name` VARCHAR(20) DEFAULT NULL COMMENT '真实姓名',
    `role` TINYINT NOT NULL DEFAULT 0 COMMENT '角色:0学生,1社长,2管理员',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态:0禁用,1正常',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `gender` VARCHAR(10) DEFAULT NULL COMMENT '性别',
    `phone` VARCHAR(20) DEFAULT NULL COMMENT '手机号',
    PRIMARY KEY (`user_id`),
    UNIQUE KEY `uk_student_id` (`student_id`),
    UNIQUE KEY `uk_username` (`username`),
    KEY `idx_role` (`role`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- 2. 社团表
CREATE TABLE `club` (
    `club_id` INT NOT NULL AUTO_INCREMENT COMMENT '社团ID',
    `club_name` VARCHAR(100) NOT NULL COMMENT '社团名称',
    `type` VARCHAR(50) DEFAULT NULL COMMENT '社团类型',
    `introduction` TEXT COMMENT '简介',
    `president_id` INT NOT NULL COMMENT '社长ID',
    `status` TINYINT NOT NULL DEFAULT 0 COMMENT '0待审核,1正常,2禁用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`club_id`),
    KEY `idx_president_id` (`president_id`),
    KEY `idx_status` (`status`),
    CONSTRAINT `fk_club_president` FOREIGN KEY (`president_id`) REFERENCES `user` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='社团表';

-- 3. 社团成员表
CREATE TABLE `club_member` (
    `member_id` INT NOT NULL AUTO_INCREMENT COMMENT '成员记录ID',
    `user_id` INT NOT NULL COMMENT '用户ID',
    `club_id` INT NOT NULL COMMENT '社团ID',
    `role` TINYINT NOT NULL DEFAULT 0 COMMENT '角色:0普通成员,1副社长,2社长',
    `join_time` DATETIME DEFAULT NULL COMMENT '加入时间（审核通过时设置）',
    `leave_time` DATETIME DEFAULT NULL COMMENT '退出时间',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态:0待审核,1在籍,-1已拒绝/已退出',
    `apply_time` DATETIME DEFAULT NULL COMMENT '申请时间',
    PRIMARY KEY (`member_id`),
    UNIQUE KEY `uk_user_club` (`user_id`, `club_id`),
    KEY `idx_user_id` (`user_id`),
    KEY `idx_club_id` (`club_id`),
    KEY `idx_status` (`status`),
    CONSTRAINT `fk_member_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_member_club` FOREIGN KEY (`club_id`) REFERENCES `club` (`club_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='社团成员表';

-- 4. 活动表
CREATE TABLE `activity` (
    `activity_id` INT NOT NULL AUTO_INCREMENT COMMENT '活动ID',
    `club_id` INT NOT NULL COMMENT '所属社团ID',
    `title` VARCHAR(200) NOT NULL COMMENT '活动标题',
    `content` TEXT COMMENT '活动内容',
    `event_time` DATETIME NOT NULL COMMENT '活动时间',
    `location` VARCHAR(200) NOT NULL COMMENT '活动地点',
    `max_participants` INT NOT NULL DEFAULT 30 COMMENT '人数上限',
    `current_participants` INT NOT NULL DEFAULT 0 COMMENT '当前报名人数',
    `checkin_code` VARCHAR(6) DEFAULT NULL COMMENT '签到码',
    `code_expiry` DATETIME DEFAULT NULL COMMENT '签到码有效期',
    `status` TINYINT NOT NULL DEFAULT 0 COMMENT '0待审核,1可报名,2进行中,3已结束,4已取消',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`activity_id`),
    KEY `idx_club_id` (`club_id`),
    KEY `idx_event_time` (`event_time`),
    KEY `idx_status` (`status`),
    CONSTRAINT `fk_activity_club` FOREIGN KEY (`club_id`) REFERENCES `club` (`club_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='活动表';

-- 5. 活动报名表
CREATE TABLE `enroll` (
    `enroll_id` INT NOT NULL AUTO_INCREMENT COMMENT '报名ID',
    `user_id` INT NOT NULL COMMENT '用户ID',
    `activity_id` INT NOT NULL COMMENT '活动ID',
    `checkin_status` TINYINT NOT NULL DEFAULT 0 COMMENT '0未签到,1已签到',
    `enroll_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '报名时间',
    `checkin_time` DATETIME DEFAULT NULL COMMENT '签到时间',
    PRIMARY KEY (`enroll_id`),
    UNIQUE KEY `uk_user_activity` (`user_id`, `activity_id`),
    KEY `idx_user_id` (`user_id`),
    KEY `idx_activity_id` (`activity_id`),
    CONSTRAINT `fk_enroll_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_enroll_activity` FOREIGN KEY (`activity_id`) REFERENCES `activity` (`activity_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='活动报名表';

-- 6. 签到表
CREATE TABLE `check_in` (
    `check_id` INT NOT NULL AUTO_INCREMENT COMMENT '签到记录ID',
    `user_id` INT NOT NULL COMMENT '用户ID',
    `activity_id` INT NOT NULL COMMENT '活动ID',
    `check_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '签到时间',
    `check_code` VARCHAR(6) NOT NULL COMMENT '签到码',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1签到成功,0失败',
    PRIMARY KEY (`check_id`),
    UNIQUE KEY `uk_user_activity` (`user_id`, `activity_id`),
    KEY `idx_user_id` (`user_id`),
    KEY `idx_activity_id` (`activity_id`),
    CONSTRAINT `fk_checkin_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_checkin_activity` FOREIGN KEY (`activity_id`) REFERENCES `activity` (`activity_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='签到表';

-- 7. 活动成果表（保留 image_url 字段）
CREATE TABLE `activity_result` (
    `result_id` INT NOT NULL AUTO_INCREMENT COMMENT '成果ID',
    `activity_id` INT NOT NULL COMMENT '活动ID',
    `content` TEXT COMMENT '文字成果',
    `image_url` VARCHAR(500) DEFAULT NULL COMMENT '图片路径',
    `upload_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
    PRIMARY KEY (`result_id`),
    KEY `idx_activity_id` (`activity_id`),
    CONSTRAINT `fk_result_activity` FOREIGN KEY (`activity_id`) REFERENCES `activity` (`activity_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='活动成果表';

-- 8. 系统日志表
CREATE TABLE `sys_log` (
    `log_id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '日志ID',
    `operator_id` INT NOT NULL COMMENT '操作人ID',
    `operation_type` VARCHAR(50) NOT NULL COMMENT '操作类型',
    `content` VARCHAR(500) NOT NULL COMMENT '操作内容',
    `ip_address` VARCHAR(50) NOT NULL COMMENT 'IP地址',
    `operation_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    PRIMARY KEY (`log_id`),
    KEY `idx_operator_id` (`operator_id`),
    KEY `idx_operation_time` (`operation_time`),
    CONSTRAINT `fk_log_operator` FOREIGN KEY (`operator_id`) REFERENCES `user` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统日志表';

-- 9. 社团创建申请表（用于学生申请创建社团）
CREATE TABLE `club_application` (
    `app_id` INT NOT NULL AUTO_INCREMENT COMMENT '申请ID',
    `applicant_id` INT NOT NULL COMMENT '申请人ID',
    `club_name` VARCHAR(100) NOT NULL COMMENT '社团名称',
    `type` VARCHAR(50) DEFAULT NULL COMMENT '社团类型',
    `introduction` TEXT COMMENT '社团简介',
    `status` TINYINT NOT NULL DEFAULT 0 COMMENT '0待审核,1已通过,2已拒绝',
    `apply_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
    PRIMARY KEY (`app_id`),
    KEY `idx_applicant` (`applicant_id`),
    CONSTRAINT `fk_applicant` FOREIGN KEY (`applicant_id`) REFERENCES `user` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='社团创建申请表';