# 统一RAG API文档

## 概述

统一RAG API是基于三个本地模型服务（LLM、Embedding、Reranking）构建的完整RAG系统。

## 架构

```
用户请求
    ↓
UnifiedRAGService
    ├─→ EmbeddingService (8010) - 向量检索
    ├─→ RerankingService (8012) - 重排序
    └─→ LLMService (8001) - 生成答案
    ↓
返回结果
```

## API端点

### 1. RAG查询

**端点**: `POST /api/v1/rag/query`

**描述**: 执行完整的RAG查询流程

**请求体**:
```json
{
  "query": "什么是数据合规？",
  "top_k": 20,
  "rerank_k": 5,
  "similarity_threshold": 0.7,
  "use_reranking": true,
  "max_tokens": 2048,
  "temperature": 0.7
}
```

**参数说明**:
- `query` (string, 必需): 用户查询
- `top_k` (int, 可选): Embedding检索的文档数量，默认20
- `rerank_k` (int, 可选): Reranking后保留的文档数量，默认5
- `similarity_threshold` (float, 可选): 向量相似度阈值，默认0.7
- `use_reranking` (bool, 可选): 是否使用Reranking，默认true
- `max_tokens` (int, 可选): LLM最大生成token数，默认2048
- `temperature` (float, 可选): LLM温度参数，默认0.7

**响应**:
```json
{
  "query": "什么是数据合规？",
  "response": "数据合规是指...",
  "documents": [
    {
      "content": "文档内容...",
      "metadata": {
        "filename": "文档名",
        "source": "来源"
      },
      "score": 0.95
    }
  ],
  "used_rag": true,
  "stages_completed": ["embedding", "retrieval", "reranking", "llm"],
  "embedding_time_ms": 50.0,
  "retrieval_time_ms": 100.0,
  "reranking_time_ms": 200.0,
  "llm_time_ms": 1500.0,
  "total_time_ms": 1850.0,
  "documents_retrieved": 20,
  "documents_reranked": 5,
  "documents_used": 5,
  "confidence_score": 0.85
}
```

### 2. 健康检查

**端点**: `GET /api/v1/rag/health`

**描述**: 检查RAG服务健康状态

**响应**:
```json
{
  "status": "healthy",
  "initialized": true,
  "stats": {
    "total_queries": 100,
    "successful_queries": 95,
    "failed_queries": 5,
    "avg_response_time_ms": 2000.0
  }
}
```

### 3. 统计信息

**端点**: `GET /api/v1/rag/stats`

**描述**: 获取RAG服务统计信息

**响应**:
```json
{
  "stats": {
    "total_queries": 100,
    "successful_queries": 95,
    "failed_queries": 5,
    "avg_response_time": 2000.0,
    "total_embedding_time": 5000.0,
    "total_retrieval_time": 10000.0,
    "total_reranking_time": 20000.0,
    "total_llm_time": 150000.0,
    "initialized": true
  },
  "timestamp": "2025-11-09T12:00:00"
}
```

### 4. 配置信息

**端点**: `GET /api/v1/rag/config`

**描述**: 获取RAG配置信息

**响应**:
```json
{
  "config": {
    "embedding": {
      "api_base": "http://localhost:8010/v1",
      "api_key": "123456",
      "model": "Qwen3-Embedding-8B"
    },
    "reranking": {
      "api_base": "http://localhost:8012/v1",
      "api_key": "123456",
      "model": "Qwen3-Reranker-8B"
    },
    "llm": {
      "api_base": "http://localhost:8001/v1",
      "api_key": "123456",
      "model": "vllm",
      "temperature": 0.7,
      "max_tokens": 2048
    },
    "retrieval": {
      "initial_k": 20,
      "rerank_k": 5,
      "similarity_threshold": 0.7
    }
  },
  "timestamp": "2025-11-09T12:00:00"
}
```

## 使用示例

### cURL示例

```bash
# RAG查询
curl -X POST http://localhost:8888/api/v1/rag/query \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "query": "什么是数据合规？",
    "top_k": 20,
    "rerank_k": 5,
    "use_reranking": true
  }'

# 健康检查
curl http://localhost:8888/api/v1/rag/health

# 统计信息
curl http://localhost:8888/api/v1/rag/stats

# 配置信息
curl http://localhost:8888/api/v1/rag/config
```

### Python示例

```python
import requests

# RAG查询
response = requests.post(
    "http://localhost:8888/api/v1/rag/query",
    headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer YOUR_TOKEN"
    },
    json={
        "query": "什么是数据合规？",
        "top_k": 20,
        "rerank_k": 5,
        "use_reranking": True
    }
)

result = response.json()
print(f"回答: {result['response']}")
print(f"检索文档数: {result['documents_retrieved']}")
print(f"使用文档数: {result['documents_used']}")
print(f"总耗时: {result['total_time_ms']}ms")
```

## RAG流程说明

### 三阶段流程

1. **Embedding阶段** (端口 8010)
   - 将用户查询转换为向量
   - 在向量数据库中搜索相似文档
   - 返回Top-K候选文档

2. **Reranking阶段** (端口 8012)
   - 对Top-K文档进行精确重排序
   - 使用交叉编码器评估相关性
   - 选择Top-N最相关文档

3. **LLM阶段** (端口 8001)
   - 将问题和检索到的文档作为上下文
   - 生成基于文档的准确回答
   - 返回最终答案

### 性能指标

- `embedding_time_ms`: Embedding阶段耗时
- `retrieval_time_ms`: 向量检索耗时
- `reranking_time_ms`: 重排序耗时
- `llm_time_ms`: LLM生成耗时
- `total_time_ms`: 总耗时

## 错误处理

如果某个阶段失败，服务会：
1. 记录错误日志
2. 尝试继续执行后续阶段
3. 返回部分结果或错误信息

## 最佳实践

1. **参数调优**
   - 简单查询：`top_k=10, rerank_k=3`
   - 复杂查询：`top_k=30, rerank_k=10`
   - 快速响应：`use_reranking=false`

2. **性能优化**
   - 使用缓存减少重复查询
   - 调整`top_k`和`rerank_k`平衡准确性和速度
   - 监控各阶段耗时

3. **错误处理**
   - 检查`used_rag`字段确认是否使用了RAG
   - 检查`error`字段获取错误信息
   - 检查`confidence_score`评估结果可信度

## 迁移指南

### 从SimpleRAGService迁移

旧代码：
```python
result = await simple_rag_service.ask_question(query)
```

新代码：
```python
from app.services.rag_adapter import rag_adapter
result = await rag_adapter.query(query=query)
```

### 从其他RAG服务迁移

使用`rag_adapter`提供统一的接口，保持向后兼容。

## 相关文档

- [RAG重构方案](./RAG_REFACTORING_PLAN.md)
- [RAG重构进度](./RAG_REFACTORING_PROGRESS.md)
- [本地LLM配置](./LOCAL_LLM_EMBEDDING_SETUP.md)

