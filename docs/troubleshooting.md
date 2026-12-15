# 踩坑记录

1. **`db4free.net` 已不是免费 MySQL 服务** → 改用 freesqldatabase.com。
2. **建表时报 `#1046 - No database selected`** → 在 phpMyAdmin 先点数据库，或在 SQL 前加 `USE db;`。
3. **Chatflow 里 USER 提示词不包含 `sys.query` 会报错**（"user message 中必须包含 sys.query"）。
4. **迭代输入搜不到变量**：搜的是变量名不是节点名；迭代内部的 item 只暴露 `item` 对象，不能直接取子字段。
   - 解决：代码节点先拼好 SQL 字符串数组（`sqls`），迭代只执行 item。
5. **撤销（Ctrl+Z）会把迭代输入等配置一起撤掉** → 少用撤销，多发布。
6. **导出 DSL 变成 `.ifpkg`** → 是 zip，解包出 `app.yaml` 即可当 DSL 用。
7. **模型响应慢**：gpt-5 偶尔 60 秒+；可换 deepseek-chat。