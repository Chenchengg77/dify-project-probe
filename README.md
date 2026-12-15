# 项目追问采集器（Dify Chatflow + MySQL）

> 输入你的项目材料（README / 项目描述），自动生成 8 个面试追问并写入 MySQL 题库。

## 截图

| 运行结果 | 数据库（8 行） |
|---|---|
| ![运行](docs/01-run.png) | ![数据库](docs/02-db.png) |

## 流程图

```
开始（项目材料 = sys.query）
  └→ LLM：输出 {project, questions[8]} JSON
      └→ 代码执行：解析 JSON + 拼 8 条 INSERT（做单引号转义）
          └→ 迭代（输入 sqls，Array[String]）
               └→ SQL Execute：SQL 查询语句 = 当前迭代 item
                   └→ 直接回复：✅ 已写入 question_bank / 项目 / 题数
```

## 数据库

免费 MySQL 8（freesqldatabase.com，5MB）。表结构见 `sql/schema.sql`。

- `question_bank`：题库（project / capability / layer / question / focus / reference / pitfall）
- `attempts`：作答记录（为 App2 预留）

## 设计说明

### 为什么让代码节点拼 SQL

Dify 迭代项只暴露 `item`（Object），**拿不到 capability 等子字段**。所以在代码节点里
把每条 INSERT 拼成字符串（Array[String]），迭代只需要执行：

```
SQL 查询语句 = 当前迭代 item
```

### 转义

- 提示词要求 LLM 输出中不要出现英文单引号
- 代码里仍对 `'`、`\`、换行做转义，防止 SQL 语法错误

### 模型

默认 `gpt-5`（Dify 沙盒模型）；可换成 `deepseek-chat`（更省钱）。

## 导入 / 复现

1. 建表：在 MySQL 里执行 `sql/schema.sql`
2. Dify 安装 Database 插件（作者 hjlarry），凭据填：
   `mysql+pymysql://<user>:<password>@<host>:3306/<db>`
3. 工作室 → **导入 DSL**，选 `dsl/collector.yml`
4. 预览里粘贴 `examples/sample-project.md`，发送

> 导出的 `.ifpkg` 是 zip 包：`manifest.yaml` + `app.yaml`；`dsl/collector.yml` 就是解包出的 app.yaml。

## 依赖

| 插件 | 版本 |
|---|---|
| hjlarry/database | 0.0.6 |
| langgenius/openai | 1.2.2 |

## 已知限制

- 同一项目重复运行会**重复插入**（没有去重）
- 免费库 5MB，容量很小
- 目前只有 App1（采集入库）；**App2 模拟面试（查库 → 评分 → 弱项）还没做**
- 材料是纯文本（粘贴），不支持上传 PDF/DOCX