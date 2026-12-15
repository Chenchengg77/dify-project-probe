# 踩坑记录

1. **`db4free.net` 已不是免费 MySQL 服务** → 改用 freesqldatabase.com。
2. **建表时报 `#1046 - No database selected`** → 在 phpMyAdmin 先点数据库，或在 SQL 前加 `USE db;`。
3. **Chatflow 里 USER 提示词不包含 `sys.query` 会报错**（"user message 中必须包含 sys.query"）。
4. **迭代输入搜不到变量**：搜的是变量名不是节点名；迭代内部的 item 只暴露 `item` 对象，不能直接取子字段。
   - 解决：代码节点先拼好 SQL 字符串数组（`sqls`），迭代只执行 item。
5. **撤销（Ctrl+Z）会把迭代输入等配置一起撤掉** → 少用撤销，多发布。
6. **导出 DSL 变成 `.ifpkg`** → 是 zip，解包出 `app.yaml` 即可当 DSL 用。
7. **模型响应慢**：gpt-5 偶尔 60 秒+；可换 deepseek-chat。
8. **SQL 里的 `{{会话变量 current_id}}` 是手打的字面文本**：变量必须用 `/` 选择器插入（显示成灰色标签），否则 MySQL 报 1064 语法错误。
9. **迭代项只有 `item`（Object），拿不到子字段**：在代码里拼 SQL 字符串，迭代 SQL 只放一个 item 变量。
10. **同名 SQL 节点在变量选择器里无法区分** → 双击节点标题改名（汇总查询 / 写入作答 / 查下一题 / 取当前题），改名后要重新选一次变量。
11. **汇总回复显示 `Query executed successfully. Affected rows: 1`** → 直接回复引用了 insert SQL 的 text；改成「汇总查询 → text」。
12. **`max_user_connections`**：Dify 插件 + phpMyAdmin 同时用可能超免费库连接上限 → 等连接回收，或只保留一个 phpMyAdmin 标签。
13. **答完 8 题后重新开始会提示"题库里没有找到这个项目的题"** → 因为所有题都有 attempts，`LEFT JOIN ... IS NULL` 取不到未答题；需先 `DELETE FROM attempts;`。