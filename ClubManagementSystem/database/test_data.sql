-- ============================================================
-- 测试数据插入脚本（覆盖所有功能）
-- 前提：已执行建表脚本
-- ============================================================

USE `club_management`;

-- 1. 用户表 (user)
-- 密码均为明文 '123456'，实际使用需加密，此处为测试方便
INSERT INTO `user` (`student_id`, `username`, `password`, `real_name`, `role`, `status`, `gender`, `phone`) VALUES
('20240001', 'admin', 'pbkdf2_sha256$123456', '系统管理员', 2, 1, '男', '13800000001'),
('20241001', 'zhang_president', '123456', '张社长', 1, 1, '男', '13800000002'),
('20241002', 'li_president', '123456', '李社长', 1, 1, '女', '13800000003'),
('20242001', 'wang_student', '123456', '王同学', 0, 1, '男', '13800000004'),
('20242002', 'li_student', '123456', '李同学', 0, 1, '女', '13800000005'),
('20242003', 'zhao_student', '123456', '赵同学', 0, 1, '男', '13800000006'),
('20242004', 'qian_student', '123456', '钱同学', 0, 1, '女', '13800000007'),
('20242005', 'sun_student', '123456', '孙同学', 0, 1, '男', '13800000008'),
('20242006', 'zhou_student', '123456', '周同学', 0, 1, '女', '13800000009'),
('20242007', 'wu_student', '123456', '吴同学', 0, 1, '男', '13800000010'),
('20242008', 'zheng_student', '123456', '郑同学', 0, 1, '女', '13800000011');

-- 2. 社团表 (club)
INSERT INTO `club` (`club_name`, `type`, `introduction`, `president_id`, `status`) VALUES
('计算机协会', '学术类', '全校最大的计算机技术社团，定期举办编程讲座和竞赛', 2, 1),
('篮球社', '体育类', '热爱篮球，组织校内联赛和训练', 3, 1),
('音乐社', '文艺类', '音乐爱好者的聚集地，定期举办音乐节', 2, 1),   -- 社长张社长同时管理两个社团
('志愿者协会', '志愿类', '组织校内外公益活动', 3, 1),
('英语角', '学术类', '提升英语口语能力，举办英语角活动', 2, 1),
('摄影社', '文艺类', '摄影技巧交流，外拍活动', 3, 1);

-- 3. 社团成员表 (club_member)
-- 为每个社团添加社长及成员
-- 计算机协会: 社长user_id=2, 成员: 4,5,6,7
INSERT INTO `club_member` (`user_id`, `club_id`, `role`, `status`, `join_time`, `apply_time`) VALUES
(2, 1, 2, 1, NOW(), NOW()),
(4, 1, 0, 1, NOW(), NOW()),
(5, 1, 0, 1, NOW(), NOW()),
(6, 1, 0, 1, NOW(), NOW()),
(7, 1, 0, 1, NOW(), NOW());

-- 篮球社: 社长user_id=3, 成员: 4,8,9
INSERT INTO `club_member` (`user_id`, `club_id`, `role`, `status`, `join_time`, `apply_time`) VALUES
(3, 2, 2, 1, NOW(), NOW()),
(4, 2, 0, 1, NOW(), NOW()),
(8, 2, 0, 1, NOW(), NOW()),
(9, 2, 0, 1, NOW(), NOW());

-- 音乐社: 社长user_id=2, 成员: 5,10,11
INSERT INTO `club_member` (`user_id`, `club_id`, `role`, `status`, `join_time`, `apply_time`) VALUES
(2, 3, 2, 1, NOW(), NOW()),
(5, 3, 0, 1, NOW(), NOW()),
(10, 3, 0, 1, NOW(), NOW()),
(11, 3, 0, 1, NOW(), NOW());

-- 志愿者协会: 社长user_id=3, 成员: 6,7,8
INSERT INTO `club_member` (`user_id`, `club_id`, `role`, `status`, `join_time`, `apply_time`) VALUES
(3, 4, 2, 1, NOW(), NOW()),
(6, 4, 0, 1, NOW(), NOW()),
(7, 4, 0, 1, NOW(), NOW()),
(8, 4, 0, 1, NOW(), NOW());

-- 英语角: 社长user_id=2, 成员: 9,10,11
INSERT INTO `club_member` (`user_id`, `club_id`, `role`, `status`, `join_time`, `apply_time`) VALUES
(2, 5, 2, 1, NOW(), NOW()),
(9, 5, 0, 1, NOW(), NOW()),
(10, 5, 0, 1, NOW(), NOW()),
(11, 5, 0, 1, NOW(), NOW());

-- 摄影社: 社长user_id=3, 成员: 4,5,6
INSERT INTO `club_member` (`user_id`, `club_id`, `role`, `status`, `join_time`, `apply_time`) VALUES
(3, 6, 2, 1, NOW(), NOW()),
(4, 6, 0, 1, NOW(), NOW()),
(5, 6, 0, 1, NOW(), NOW()),
(6, 6, 0, 1, NOW(), NOW());

-- 4. 活动表 (activity)
-- 计算机协会 (club_id=1) 的活动
INSERT INTO `activity` (`club_id`, `title`, `content`, `event_time`, `location`, `max_participants`, `current_participants`, `status`) VALUES
(1, 'Python入门讲座', '面向新手的Python编程入门', DATE_ADD(NOW(), INTERVAL 2 DAY), '教学楼A101', 30, 0, 1),
(1, '算法竞赛培训', '备战ACM校赛，讲解经典算法', DATE_ADD(NOW(), INTERVAL 5 DAY), '机房C301', 40, 0, 1),
(1, 'Git版本控制实战', '团队协作中的Git使用技巧', DATE_ADD(NOW(), INTERVAL 10 DAY), '线上腾讯会议', 50, 0, 1),
(1, '年度总结大会', '总结社团年度工作，表彰优秀成员', DATE_ADD(NOW(), INTERVAL -30 DAY), '报告厅', 60, 45, 3),  -- 已结束
(1, 'C++基础讲座', 'C++入门与进阶', DATE_ADD(NOW(), INTERVAL -60 DAY), '教学楼B201', 30, 30, 3);  -- 已结束，满员

-- 篮球社 (club_id=2) 的活动
INSERT INTO `activity` (`club_id`, `title`, `content`, `event_time`, `location`, `max_participants`, `current_participants`, `status`) VALUES
(2, '3v3篮球赛', '校内3v3篮球对抗赛', DATE_ADD(NOW(), INTERVAL 3 DAY), '篮球场', 48, 0, 1),
(2, '篮球技巧训练', '运球、投篮专项训练', DATE_ADD(NOW(), INTERVAL 7 DAY), '体育馆', 20, 0, 1),
(2, '篮球友谊赛', '与隔壁学校交流赛', DATE_ADD(NOW(), INTERVAL 14 DAY), '篮球场', 30, 0, 1),
(2, '年度篮球联赛', '各院系篮球联赛', DATE_ADD(NOW(), INTERVAL -20 DAY), '篮球场', 50, 32, 3);  -- 已结束

-- 音乐社 (club_id=3) 的活动
INSERT INTO `activity` (`club_id`, `title`, `content`, `event_time`, `location`, `max_participants`, `current_participants`, `status`) VALUES
(3, '吉他教学公开课', '吉他入门与进阶技巧', DATE_ADD(NOW(), INTERVAL 1 DAY), '音乐教室', 15, 0, 1),
(3, '校园音乐节', '乐队表演、歌手大赛', DATE_ADD(NOW(), INTERVAL 20 DAY), '大礼堂', 100, 0, 1),
(3, '声乐指导', '专业声乐老师指导', DATE_ADD(NOW(), INTERVAL 4 DAY), '音乐厅', 20, 0, 1),
(3, '音乐交流沙龙', '古典音乐鉴赏', DATE_ADD(NOW(), INTERVAL -10 DAY), '活动中心', 30, 12, 3);  -- 已结束

-- 志愿者协会 (club_id=4) 的活动
INSERT INTO `activity` (`club_id`, `title`, `content`, `event_time`, `location`, `max_participants`, `current_participants`, `status`) VALUES
(4, '敬老院慰问', '去敬老院看望老人', DATE_ADD(NOW(), INTERVAL 6 DAY), '夕阳红敬老院', 20, 0, 1),
(4, '校园环保行', '清理校园垃圾，宣传环保', DATE_ADD(NOW(), INTERVAL 12 DAY), '校园', 40, 0, 1),
(4, '支教活动', '去小学支教', DATE_ADD(NOW(), INTERVAL -15 DAY), '希望小学', 10, 10, 3);  -- 已结束

-- 英语角 (club_id=5) 的活动
INSERT INTO `activity` (`club_id`, `title`, `content`, `event_time`, `location`, `max_participants`, `current_participants`, `status`) VALUES
(5, '英语角-日常会话', '练习日常英语对话', DATE_ADD(NOW(), INTERVAL 2 DAY), '外语楼203', 25, 0, 1),
(5, '英语演讲比赛', '校内英语演讲比赛', DATE_ADD(NOW(), INTERVAL 9 DAY), '报告厅', 30, 0, 1),
(5, '四级考前辅导', '英语四级备考技巧', DATE_ADD(NOW(), INTERVAL -5 DAY), '外语楼101', 40, 18, 3);  -- 已结束

-- 摄影社 (club_id=6) 的活动
INSERT INTO `activity` (`club_id`, `title`, `content`, `event_time`, `location`, `max_participants`, `current_participants`, `status`) VALUES
(6, '人像摄影讲座', '人像摄影技巧分享', DATE_ADD(NOW(), INTERVAL 3 DAY), '艺术楼301', 20, 0, 1),
(6, '校园采风活动', '校园风景拍摄实践', DATE_ADD(NOW(), INTERVAL 8 DAY), '校园', 15, 0, 1),
(6, '摄影展', '成员优秀作品展览', DATE_ADD(NOW(), INTERVAL 18 DAY), '图书馆大厅', 50, 0, 1);

-- 5. 活动报名表 (enroll) 和签到表 (check_in)
-- 为一些活动创建报名记录和签到记录
-- 计算机协会的Python讲座 (activity_id=1) 尚未开始，模拟几个报名
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`) VALUES
(4, 1, 0, NOW()),
(5, 1, 0, NOW()),
(6, 1, 0, NOW());

-- 计算机协会已结束的活动 年度总结大会 (activity_id=4) 报名和签到
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`, `checkin_time`) VALUES
(4, 4, 1, DATE_ADD(NOW(), INTERVAL -40 DAY), DATE_ADD(NOW(), INTERVAL -30 DAY)),
(5, 4, 1, DATE_ADD(NOW(), INTERVAL -40 DAY), DATE_ADD(NOW(), INTERVAL -30 DAY)),
(6, 4, 1, DATE_ADD(NOW(), INTERVAL -40 DAY), DATE_ADD(NOW(), INTERVAL -30 DAY)),
(7, 4, 0, DATE_ADD(NOW(), INTERVAL -40 DAY), NULL);  -- 报名未签到

INSERT INTO `check_in` (`user_id`, `activity_id`, `check_code`, `status`) VALUES
(4, 4, '123456', 1),
(5, 4, '123456', 1),
(6, 4, '123456', 1);

-- 篮球社3v3篮球赛 (activity_id=6) 模拟报名
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`) VALUES
(4, 6, 0, NOW()),
(8, 6, 0, NOW()),
(9, 6, 0, NOW());

-- 音乐社吉他教学 (activity_id=10) 模拟报名
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`) VALUES
(5, 10, 0, NOW()),
(10, 10, 0, NOW()),
(11, 10, 0, NOW());

-- 志愿者协会已结束的支教活动 (activity_id=14) 报名和签到
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`, `checkin_time`) VALUES
(6, 14, 1, DATE_ADD(NOW(), INTERVAL -20 DAY), DATE_ADD(NOW(), INTERVAL -15 DAY)),
(7, 14, 1, DATE_ADD(NOW(), INTERVAL -20 DAY), DATE_ADD(NOW(), INTERVAL -15 DAY)),
(8, 14, 1, DATE_ADD(NOW(), INTERVAL -20 DAY), DATE_ADD(NOW(), INTERVAL -15 DAY));

INSERT INTO `check_in` (`user_id`, `activity_id`, `check_code`, `status`) VALUES
(6, 14, '654321', 1),
(7, 14, '654321', 1),
(8, 14, '654321', 1);

-- 英语角四级考前辅导 (activity_id=17) 报名和签到
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`, `checkin_time`) VALUES
(9, 17, 1, DATE_ADD(NOW(), INTERVAL -10 DAY), DATE_ADD(NOW(), INTERVAL -5 DAY)),
(10, 17, 1, DATE_ADD(NOW(), INTERVAL -10 DAY), DATE_ADD(NOW(), INTERVAL -5 DAY)),
(11, 17, 0, DATE_ADD(NOW(), INTERVAL -10 DAY), NULL);  -- 未签到

INSERT INTO `check_in` (`user_id`, `activity_id`, `check_code`, `status`) VALUES
(9, 17, '111111', 1),
(10, 17, '111111', 1);

-- 6. 活动成果表 (activity_result)
-- 为已结束的活动插入成果
INSERT INTO `activity_result` (`activity_id`, `content`, `image_url`) VALUES
(4, '年度总结大会圆满成功，表彰了10名优秀社员，社长总结了全年工作。', '/media/activity_results/summary1.jpg'),
(4, '活动现场照片集锦，气氛热烈。', '/media/activity_results/summary2.jpg'),
(5, 'C++讲座顺利结束，参与同学表示收获很大。', '/media/activity_results/cpp_lecture.jpg'),
(9, '篮球联赛冠军诞生，计算机学院夺冠！', '/media/activity_results/basketball_league.jpg'),
(13, '音乐交流沙龙完美收官，同学们分享了古典音乐心得。', '/media/activity_results/music_salon.jpg'),
(14, '支教活动圆满结束，孩子们学到了新知识。', '/media/activity_results/teaching.jpg'),
(17, '四级考前辅导帮助同学们提高了应试技巧。', '/media/activity_results/english_training.jpg');

-- 7. 社团创建申请 (club_application)
-- 学生申请创建新社团（待审核）
INSERT INTO `club_application` (`applicant_id`, `club_name`, `type`, `introduction`, `status`) VALUES
(7, '棋类协会', '体育类', '围棋、象棋爱好者交流平台', 0),
(8, '动漫社', '文艺类', '二次元文化分享，cosplay活动', 0),
(9, '机器人社', '学术类', '机器人制作与编程竞赛', 0),
(10, '书法社', '文艺类', '弘扬传统书法艺术', 0);

-- 已通过的申请（测试管理员审核功能）
INSERT INTO `club_application` (`applicant_id`, `club_name`, `type`, `introduction`, `status`) VALUES
(11, '舞蹈社', '文艺类', '街舞、民族舞教学', 1);  -- 已通过，但尚未创建社团（实际审核时会创建）

-- 已拒绝的申请
INSERT INTO `club_application` (`applicant_id`, `club_name`, `type`, `introduction`, `status`) VALUES
(6, '电竞社', '体育类', '电子竞技交流', 2);

-- 8. 系统日志表 (sys_log)
-- 模拟一些操作日志
INSERT INTO `sys_log` (`operator_id`, `operation_type`, `content`, `ip_address`) VALUES
(2, 'POST', '创建社团 计算机协会', '127.0.0.1'),
(2, 'PUT', '修改社团信息 计算机协会', '127.0.0.1'),
(3, 'POST', '发布活动 篮球赛', '127.0.0.1'),
(1, 'DELETE', '删除用户 user_id=12', '127.0.0.1'),
(1, 'POST', '审核社团申请 通过 舞蹈社', '127.0.0.1'),
(2, 'POST', '审核成员申请 通过 王同学', '127.0.0.1'),
(3, 'POST', '生成签到码 活动ID 6', '127.0.0.1'),
(1, 'POST', '新增用户 郑同学', '127.0.0.1');

-- 9. 补充 `activity_result` 的图片路径（示例）
-- 实际使用时需要确保对应图片文件存在，此处仅作演示
UPDATE `activity_result` SET `image_url` = '/media/activity_results/summary1.jpg' WHERE `result_id` = 1;
UPDATE `activity_result` SET `image_url` = '/media/activity_results/summary2.jpg' WHERE `result_id` = 2;
UPDATE `activity_result` SET `image_url` = '/media/activity_results/cpp_lecture.jpg' WHERE `result_id` = 3;
UPDATE `activity_result` SET `image_url` = '/media/activity_results/basketball_league.jpg' WHERE `result_id` = 4;
UPDATE `activity_result` SET `image_url` = '/media/activity_results/music_salon.jpg' WHERE `result_id` = 5;
UPDATE `activity_result` SET `image_url` = '/media/activity_results/teaching.jpg' WHERE `result_id` = 6;
UPDATE `activity_result` SET `image_url` = '/media/activity_results/english_training.jpg' WHERE `result_id` = 7;

-- 10. 确保活动状态正确（根据时间自动更新，但为测试数据手动设置）
-- 已结束的活动已经手动设置 status=3
-- 进行中的活动可设置为 status=2 用于测试签到功能（例如把某个活动时间改为过去且未结束）
-- 将计算机协会的算法培训活动时间改为2小时前，状态设为进行中，用于测试签到
UPDATE `activity` SET `event_time` = DATE_SUB(NOW(), INTERVAL 2 HOUR), `status` = 2 WHERE `activity_id` = 2;
-- 为这个活动生成一个签到码（模拟社长生成，实际通过前端生成）
UPDATE `activity` SET `checkin_code` = '888888', `code_expiry` = DATE_ADD(NOW(), INTERVAL 6 HOUR) WHERE `activity_id` = 2;

-- 为学生王同学报名该活动
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`) VALUES
(4, 2, 0, NOW());

-- 为方便测试签到，再添加一个学生报名
INSERT INTO `enroll` (`user_id`, `activity_id`, `checkin_status`, `enroll_time`) VALUES
(5, 2, 0, NOW());