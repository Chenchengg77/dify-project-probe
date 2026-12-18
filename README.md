# 项目追问模拟器（Dify Chatflow + MySQL）

> 输入项目材料 → 生成 8 个面试追问并写入题库 → 逐题模拟面试、评分、记录作答、按得分汇总并导出 DOCX 报告。

两个 Chatflow 共享同一个 MySQL：**采集器**负责把材料变成题库，**面试官**负责读库出题与评分。

## 截图

**App1 采集器「项目追问采集器」**

| 运行结果（生成 8 题并写库） | 题库（question_bank 8 行） |
|---|---|
| ![App1 运行](docs/01-app1-run.png) | ![App1 题库](docs/02-app1-db.png) |

**App1 文件上传（文档提取器：PDF / DOCX）**

![App1 上传](docs/07-app1-upload.png)

**App2 模拟面试官「模拟面试官」**

| 画布（20 节点状态机） | 逐题评分（得分 + 点评 + 下一题） |
|---|---|
| ![App2 画布](docs/03-app2-flow.png) | ![App2 评分](docs/04-app2-score.png) |

| 报告导出（Markdown Exporter → DOCX） | 作答记录（attempts 8 行） |
|---|---|
| ![App2 报告](docs/08-app2-report.png) | ![App2 attempts](docs/06-app2-db.png) |

## 架构

```
App1 采集器「项目追问采集器」                App2 模拟面试官「模拟面试官」
  项目材料                                    用户输入项目名
     ↓                                            ↓
  LLM 生成 8 题 JSON                         查 question_bank（未答题）
     ↓                                            ↓
  代码解析 + 拼 SQL                          用户作答 → LLM 评分
     ↓                                            ↓
  迭代（先删后插）──→ question_bank ←──── 写入 attempts
                                                  ↓
                                              汇总查询（按 score 排序）
```

| 应用 | 职责 | 输入 | 输出 |
|---|---|---|---|
| App1 项目追问采集器 | 材料 → 题库 | 项目 README/描述 | 8 条追问写入 `question_bank` |
| App2 模拟面试官 | 题库 → 问答评分 | 项目名 + 逐题回答 | 评分、下一题、汇总、DOCX 报告 |

## App1：项目追问采集器

```
开始（文本 = sys.query；文件 = sys.files）
  └→ 文档提取器：sys.files → text（无文件时为空）
      └→ LLM：输出 {project, questions[8]} JSON
          └→ 代码执行：解析 JSON + 拼 2 条 DELETE + 8 条 INSERT（单引号转义）
              └→ 迭代（输入 sqls，Array[String]，共 10 条）
                   └→ SQL Execute：SQL 查询语句 = 当前迭代 item
                       └→ 直接回复：✅ 已写入 question_bank / 项目 / 题数
```

> 材料支持两种方式：在输入框粘贴文本，或通过「功能 → 文件上传」上传 PDF / DOCX；文档内容由「文档提取器」节点转成文本。

> 重新采集 = 覆盖：先删该项目的历史作答（attempts）和旧题（question_bank），再写入新 8 条，避免重复插入。

## App2：模拟面试官

会话变量只有两个：`project`（当前项目名）、`current_id`（当前作答题目的 id）。

```
开始（sys.query = 用户这一轮说的话）
  └→ 条件分支：project 为空？
       ├ IF（第一轮：输入项目名）
       │   查首题（SQL：LEFT JOIN attempts，取未答题）
       │    → 解析首题（代码）
       │    → 设首题状态（project / current_id）
       │    → 回复首题
       └ ELSE（后续：输入 = 回答）
           取当前题（SQL，md）
            → 评分（LLM）
            → 解析评分（代码：解析 JSON + 拼 INSERT attempts）
            → 写入作答（SQL）
            → 查下一题（SQL：LEFT JOIN attempts，取未答题）
            → 解析下一题（代码：has_next / next_reply）
            → 还有题？
                 ├ IF  → 更新当前题（current_id）→ 回复得分与下一题
                 └ ELSE → 汇总查询（SQL，json）→ 报告拼接（代码）→ 重置会话 → Markdown➡DOCX（导出）→ 回复汇总
```

### 设计取舍

- **不把题目放进会话变量**：每轮按 `current_id` 从库里取，状态只留 2 个变量，避免"会话变量里存着旧题"。
- **用 `LEFT JOIN attempts ... a.id IS NULL` 找下一题**：不用在会话里维护 idx / 题库数组。
- **SQL 由代码拼**：单引号/反斜杠/换行都转义；Dify 的迭代项拿不到对象子字段，所以先把 SQL 拼成字符串数组。
- **重新采集 = 覆盖**：代码节点把「2 条 DELETE（先 attempts 后 question_bank）+ 8 条 INSERT」拼进 `sqls`，迭代按顺序执行；避免重复插入。
- **随机出题**：`查首题` / `查下一题` 使用 `ORDER BY RAND()`，每次出题顺序不同。
- **报告式导出**：代码节点把 8 行数据拼成「标题 + 总览 + 成绩一览 + 逐题点评」的 Markdown，再交给 Markdown Exporter 转 DOCX；比直接塞 SQL 表格排版好（长文本不再把「能力点」列挤成竖排）。
- **节点改名**：同名 SQL 节点在变量选择器里无法区分，重命名后引用一目了然（改名后要重新选一次变量）。

## 数据库

免费 MySQL 8（freesqldatabase.com，5MB）。表结构见 `sql/schema.sql`。

- `question_bank`：题库（project / capability / layer / question / focus / reference / pitfall）
- `attempts`：作答记录（question_id / answer / score / feedback）

## 导入 / 复现

1. 建表：在 MySQL 里执行 `sql/schema.sql`
2. Dify 安装 Database 插件（作者 hjlarry），凭据填：
   `mysql+pymysql://<user>:<password>@<host>:3306/<db>`
3. 工作室 → **导入 DSL**：`dsl/collector.yml` 与 `dsl/interviewer.yml`
4. App1 预览里粘贴 `examples/sample-project.md`，或上传 `examples/sample-project.docx` / `.pdf`，发送（写入 8 题）
5. App2 预览里输入 `企业制度问答助手`，逐题回答

> 导出的 `.ifpkg` 是 zip 包：`manifest.yaml` + `app.yaml`；`dsl/*.yml` 是解包出的 app.yaml。

## 依赖

| 插件 | 版本 |
|---|---|
| hjlarry/database | 0.0.6 |
| langgenius/deepseek | 0.0.29 |
| bowenliang123/md_exporter | 4.0.0 |

> LLM 用 `deepseek-flash`（Dify 模型供应商里配置 DeepSeek API Key 即可）。

## 已知限制

- 同一项目重新采集会**覆盖旧题库并清空历史作答**（没有版本/归档）
- 出题顺序随机（`ORDER BY RAND()`），同一轮顺序不可复现
- 免费库 5MB，且 `max_user_connections` 较小（Dify 插件 + phpMyAdmin 同时用可能超限）
- App1 支持粘贴文本或上传 PDF / DOCX（需有文本层）；扫描件 PDF 不支持
- 报告导出只做了 DOCX（Markdown Exporter）；没有 PDF 或在线分享链接