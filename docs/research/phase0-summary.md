# 阶段 0 调研总结

**日期**: 2026-03-14
**状态**: ✅ 已完成

---

## 调研完成情况

### PDF 提取工具 ✅

已调研 7 个工具：
- ✅ Docling (IBM 开源)
- ✅ Marker (Vik Paruchuri)
- ✅ GROBID (学术论文专用)
- ✅ PyMuPDF / pymupdf4llm (轻量快速)
- ✅ pdfplumber (表格专注)
- ✅ unstructured (统一接口)
- ✅ MinerU (中文优化)

**推荐选择**: MinerU (主) + Docling (备选)

### OCR 工具 ✅

已调研 3 个工具：
- ✅ PaddleOCR (百度，中文优秀)
- ✅ OCRmyPDF (Tesseract 包装器)
- ✅ Tesseract (老牌 OCR)

**推荐选择**: PaddleOCR

### RAG 向量库 ✅

已调研 4 个工具：
- ✅ Qdrant (Rust，高性能)
- ✅ Chroma (Python 原生，易用)
- ✅ FAISS (Meta，性能最强)
- ✅ Milvus (企业级，分布式)

**推荐选择**: Qdrant

### RAG 框架 ✅

已调研 3 个框架：
- ✅ LlamaIndex (LLM 优化)
- ✅ LangChain (生态最丰富)
- ✅ Haystack (深度搜索专注)

**推荐选择**: LlamaIndex

### Embedding/Reranker ✅

已调研 4 个模型：
- ✅ bge-m3 (多功能多语言)
- ✅ gte (阿里通义)
- ✅ jina embeddings (轻量性价比)
- ✅ bge-reranker (重排序)

**推荐选择**: bge-m3 + bge-reranker-v2-m3

---

## 最终技术栈

| 组件 | 选择 | License | 优势 |
|------|------|---------|------|
| PDF 提取 | MinerU | Apache 2.0 | 中文优秀，功能全面 |
| OCR | PaddleOCR | Apache 2.0 | 中文准确率高 |
| 向量库 | Qdrant | Apache 2.0 | 高性能易用 |
| RAG 框架 | LlamaIndex | Apache 2.0 | LLM 优化 |
| Embedding | bge-m3 | Apache 2.0 | 100+ 语言 |
| Reranker | bge-reranker-v2-m3 | Apache 2.0 | 轻量快速 |

---

## 下一步行动

### 阶段 1：项目初始化与 POC 测试

1. **项目初始化**
   - [ ] 创建完整的目录结构
   - [ ] 配置 Poetry 依赖管理
   - [ ] 配置开发工具 (pytest, black, ruff)

2. **POC 测试**
   - [ ] 测试 MinerU 中文学术 PDF 提取效果
   - [ ] 测试 Docling 备选方案
   - [ ] 测试 PaddleOCR 中文 OCR 效果
   - [ ] 测试 Qdrant + LlamaIndex 集成
   - [ ] 测试 bge-m3 中文 embedding 质量

3. **配置文件创建**
   - [ ] 创建 `configs/config.yaml` 模板
   - [ ] 创建 `.env` 模板
   - [ ] 配置各组件接口

---

## 风险与缓解措施

| 风险 | 级别 | 缓解措施 |
|------|------|----------|
| MinerU 稳定性 | MEDIUM | POC 测试验证，Docling 作为备选 |
| PaddleOCR 部署 | LOW | 提供详细安装文档 |
| bge-m3 资源占用 | MEDIUM | 量化版本，缓存机制 |
| 技术整合复杂度 | MEDIUM | 接口抽象，插件化设计 |

---

## 参考资料

- [工具调研详细报告](./tooling-survey.md)
- [技术选型文档](../planning/tech_doc.md)
