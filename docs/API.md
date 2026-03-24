# API 文档

##概述

Regulatory Flight Simulator 提供 RESTful API 接口，支持 Web 调用。

## 认证

目前 API 不需要认证。在生产环境中建议添加 API Key 认证。

## 端点

### 健康检查

```
GET /health
```

**响应：**

```json
{
  "status": "healthy",
  "service": "regulatory-flight-simulator"
}
```

### 开始检查

```
POST /api/inspection/start
```

**请求体：**

```json
{
  "basic_info": {
    "hospital_name": "string",
    "hospital_level": "string",
    "bed_count": 1000
  },
  "his_data": { ... },
  "qc_data": { ... },
  "insurance_data": { ... }
}
```

**响应：**

```json
{
  "success": true,
  "report_id": "REP20240115001",
  "hospital_name": "医院名称",
  "question_count": 20,
  "overall_risk_score": 65.5,
  "questions": [...],
  "recommendations": [...]
}
```

### 回答问题

```
POST /api/inspection/answer
```

**请求参数：**
- report_id (query): 报告 ID
- question_id (query): 问题 ID
- answer (body): 回答内容

**请求体：**

```json
{
  "answer": "医院的回答内容"
}
```

**响应：**

```json
{
  "success": true,
  "report_id": "REP20240115001",
  "followup_questions": [...]
}
```

### 获取报告

```
GET /api/inspection/report?report_id=REP20240115001
```

**响应：**

```json
{
  "success": true,
  "report_id": "REP20240115001",
  "status": "completed",
  "hospital_name": "医院名称",
  "overall_risk_score": 65.5,
  "questions": [...],
  "recommendations": [...]
}
```

## 错误码

| 错误码 | 说明 |
|--------|------|
| 400 | 请求参数错误 |
| 500 | 服务器内部错误 |

## 示例

### Python 示例

```python
import requests

# 开始检查
response = requests.post(
    "http://localhost:8000/api/inspection/start",
    json=hospital_data
)

report_id = response.json()["report_id"]

# 回答问题
response = requests.post(
    f"http://localhost:8000/api/inspection/answer?report_id={report_id}&question_id=Q001",
    json={"answer": "我们的回答"}
)

# 获取报告
response = requests.get(
    f"http://localhost:8000/api/inspection/report?report_id={report_id}"
)

print(response.json())
```

### cURL 示例

```bash
# 开始检查
curl -X POST http://localhost:8000/api/inspection/start \
  -H "Content-Type: application/json" \
  -d @hospital_data.json

# 回答问题
curl -X POST "http://localhost:8000/api/inspection/answer?report_id=REP001&question_id=Q001" \
  -H "Content-Type: application/json" \
  -d '{"answer": "我们的回答"}'

# 获取报告
curl http://localhost:8000/api/inspection/report?report_id=REP001
```
