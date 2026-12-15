项目：企业制度问答助手
技术栈：FastAPI + Chroma + BM25 + bge-m3 + bge-reranker
功能：上传制度文档（md/docx/pdf）；BM25 + 向量双路召回，RRF 融合后 rerank 取前 5；只依据片段回答并标注引用；域外问题拒答（阈值 0.06）；SSE 推送执行轨迹。
评测：120 条金标；四策略消融；难题集 Hit@1 85%~90%。
部署：Render（免费实例，冷启动约 40 秒）。