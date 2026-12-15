-- 项目追问模拟器：题库与作答记录
-- 适用于 MySQL 8（freesqldatabase.com 免费库亦可）

CREATE TABLE IF NOT EXISTS question_bank (
  id          BIGINT AUTO_INCREMENT PRIMARY KEY,
  project     VARCHAR(200) NOT NULL COMMENT '项目名（从材料里提取）',
  capability  VARCHAR(200) NOT NULL COMMENT '能力点 / 模块',
  layer       TINYINT      NOT NULL DEFAULT 1 COMMENT '追问层级 1~3',
  question    TEXT         NOT NULL COMMENT '追问问题',
  focus       VARCHAR(300) DEFAULT '' COMMENT '考察点',
  reference   TEXT COMMENT '参考答案要点',
  pitfall     TEXT COMMENT '常见坑',
  created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_project (project),
  INDEX idx_capability (capability)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='面试追问题库';

CREATE TABLE IF NOT EXISTS attempts (
  id          BIGINT AUTO_INCREMENT PRIMARY KEY,
  question_id BIGINT       NOT NULL COMMENT '关联 question_bank.id',
  answer      TEXT         COMMENT '候选人回答',
  score       TINYINT      COMMENT '0~100',
  feedback    TEXT         COMMENT '点评',
  created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_question (question_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作答记录';

-- 示例：查看某能力点下得分最低的题（App2 的「找弱项」可参考）
-- SELECT q.capability, MIN(a.score) AS worst
-- FROM attempts a JOIN question_bank q ON a.question_id = q.id
-- GROUP BY q.capability ORDER BY worst ASC;