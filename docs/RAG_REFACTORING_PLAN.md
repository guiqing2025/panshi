# RAG系统重构方案

## 📋 概述

基于三个本地模型服务（LLM、Embedding、Reranking）重构后端RAG系统，实现统一、清晰、高效的架构。

## 🎯 重构目标

1. **统一架构**：使用单一、清晰的RAG服务实现
2. **明确职责**：每个服务只负责一个功能
3. **简化配置**：集中管理配置，易于维护
4. **提高性能**：优化三阶段流程（Embedding → Reranking → LLM）
5. **易于扩展**：模块化设计，便于后续优化

## 🏗️ 新架构设计

### 架构图

```
用户请求
    ↓
┌─────────────────────────────────────┐
│  UnifiedRAGService (统一RAG服务)    │
│  - 协调整个RAG流程                  │
│  - 管理配置和错误处理               │
└──────┬──────────────────────────────┘
       │
       ├─→ EmbeddingService (8010)
       │   - 问题向量化
       │   - 向量检索 (Top-K)
       │
       ├─→ RerankingService (8012)
       │   - 文档重排序 (Top-K → Top-N)
       │
       └─→ LLMService (8001)
           - 生成最终答案
```

### 核心服务

#### 1. UnifiedRAGService (统一RAG服务)
- **职责**：协调整个RAG流程
- **功能**：
  - 接收用户查询
  - 调用Embedding服务进行检索
  - 调用Reranking服务进行重排序
  - 调用LLM服务生成答案
  - 返回结果和元数据

#### 2. EmbeddingService (已存在，需优化)
- **职责**：文本向量化和向量检索
- **功能**：
  - 使用本地Embedding服务 (8010)
  - 向量化查询和文档
  - 向量相似度搜索
  - 返回Top-K候选文档

#### 3. RerankingService (已存在，需优化)
- **职责**：文档重排序
- **功能**：
  - 使用本地Reranking服务 (8012)
  - 对候选文档进行精确排序
  - 返回Top-N最相关文档

#### 4. LLMService (已存在，需优化)
- **职责**：内容生成
- **功能**：
  - 使用本地LLM服务 (8001)
  - 基于检索文档生成答案
  - 返回最终回答

## 📁 文件结构

```
services/main-app/app/
├── services/
│   ├── unified_rag_service.py      # 新建：统一RAG服务
│   ├── embedding_service.py        # 优化：使用本地服务
│   ├── reranking_service.py        # 优化：使用本地服务
│   ├── llm_service_enhanced.py    # 优化：使用本地服务
│   └── vector_store.py             # 优化：使用本地Embedding
│
├── api/
│   └── v1/
│       └── rag.py                  # 新建：统一RAG API端点
│
└── core/
    └── rag_config.py               # 新建：RAG配置管理
```

## 🔄 重构步骤

### 阶段1：创建统一RAG服务 (1-2天)

1. **创建 UnifiedRAGService**
   - 实现三阶段流程
   - 集成三个本地服务
   - 添加错误处理和日志

2. **创建 RAG配置管理**
   - 集中管理所有RAG配置
   - 支持环境变量覆盖

3. **创建统一API端点**
   - `/api/v1/rag/query` - 标准RAG查询
   - `/api/v1/rag/stream` - 流式RAG查询
   - `/api/v1/rag/config` - 配置管理

### 阶段2：优化现有服务 (2-3天)

1. **优化 EmbeddingService**
   - 确保使用本地服务 (8010)
   - 优化错误处理
   - 添加性能监控

2. **优化 RerankingService**
   - 确保使用本地服务 (8012)
   - 优化重排序逻辑
   - 添加缓存机制

3. **优化 LLMService**
   - 确保使用本地服务 (8001)
   - 优化提示词模板
   - 添加流式支持

### 阶段3：迁移和测试 (2-3天)

1. **迁移现有API**
   - 将现有RAG API迁移到新服务
   - 保持向后兼容

2. **集成测试**
   - 测试完整RAG流程
   - 性能测试
   - 错误处理测试

3. **文档更新**
   - 更新API文档
   - 更新架构文档

### 阶段4：清理和优化 (1-2天)

1. **清理旧代码**
   - 移除冗余的RAG实现
   - 保留必要的兼容层

2. **性能优化**
   - 优化缓存策略
   - 优化并发处理
   - 添加监控指标

## 📝 实现细节

### UnifiedRAGService 接口

```python
class UnifiedRAGService:
    async def query(
        self,
        query: str,
        top_k: int = 20,
        rerank_k: int = 5,
        stream: bool = False
    ) -> RAGResponse:
        """
        统一RAG查询接口
        
        流程：
        1. Embedding阶段：向量检索 → Top-K文档
        2. Reranking阶段：重排序 → Top-N文档
        3. LLM阶段：生成答案
        """
        pass
```

### RAG配置

```python
class RAGConfig:
    # Embedding配置
    embedding_api_base: str = "http://localhost:8010/v1"
    embedding_api_key: str = "123456"
    embedding_model: str = "Qwen3-Embedding-8B"
    
    # Reranking配置
    reranking_api_base: str = "http://localhost:8012/v1"
    reranking_api_key: str = "123456"
    reranking_model: str = "Qwen3-Reranker-8B"
    
    # LLM配置
    llm_api_base: str = "http://localhost:8001/v1"
    llm_api_key: str = "123456"
    llm_model: str = "vllm"
    
    # 检索配置
    initial_k: int = 20  # Embedding检索数量
    rerank_k: int = 5    # Reranking后保留数量
    similarity_threshold: float = 0.7
```

## ✅ 验收标准

1. **功能完整性**
   - ✅ 三阶段RAG流程正常工作
   - ✅ 所有API端点正常响应
   - ✅ 错误处理完善

2. **性能指标**
   - ✅ 查询响应时间 < 5秒
   - ✅ 准确率 > 85%
   - ✅ 支持并发查询

3. **代码质量**
   - ✅ 代码结构清晰
   - ✅ 注释完整
   - ✅ 测试覆盖 > 80%

## 🚀 后续优化

1. **缓存机制**
   - 查询结果缓存
   - 向量缓存
   - 重排序结果缓存

2. **性能优化**
   - 批量处理
   - 异步优化
   - 连接池管理

3. **监控和日志**
   - 性能监控
   - 错误追踪
   - 使用统计

## 📅 时间估算

- **总时间**：6-10天
- **阶段1**：1-2天
- **阶段2**：2-3天
- **阶段3**：2-3天
- **阶段4**：1-2天

## ⚠️ 风险控制

1. **向后兼容**
   - 保留现有API端点
   - 逐步迁移
   - 提供迁移指南

2. **测试策略**
   - 单元测试
   - 集成测试
   - 性能测试

3. **回滚方案**
   - 保留旧代码
   - 快速切换机制
   - 数据备份

