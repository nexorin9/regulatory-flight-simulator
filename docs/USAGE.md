# 使用方法

## 快速开始

### 1. 命令行模式

```bash
# 使用示例数据进行检查
python start.py check

# 使用自己的数据文件
python start.py check -f data/hospital_data.json

# 保存报告到文件
python start.py check -f data/hospital_data.json -o reports/report_20240115.md
```

### 2. Web API 模式

启动服务后，访问：

- API 文档：http://localhost:8000/docs
- 重新文档：http://localhost:8000/redoc
- 健康检查：http://localhost:8000/health

#### 开始检查

```bash
curl -X POST http://localhost:8000/api/inspection/start \
  -H "Content-Type: application/json" \
  -d @data/hospital_data.json
```

#### 回答问题

```bash
curl -X POST http://localhost:8000/api/inspection/answer \
  -H "Content-Type: application/json" \
  -d '{
    "report_id": "REP20240115001",
    "question_id": "Q001",
    "answer": "我们严格执行相关规定..."
  }'
```

### 3. Python API 模式

```python
from src.data_loader import load_json, generate_hospital_data_summary
from src.inspection_service import InspectionService

# 加载医院数据
data = load_json("data/hospital_data.json")

# 创建服务实例
service = InspectionService()

# 运行检查
import asyncio
report = asyncio.run(service.run_inspection(data))

# 查看报告
print(f"医院：{report.hospital_name}")
print(f"问题数：{len(report.questions)}")
print(f"风险评分：{report.overall_risk_score}")
print(f"建议：{report.recommendations}")
```

## 数据格式

### JSON 格式

```json
{
  "basic_info": {
    "hospital_name": "医院名称",
    "hospital_level": "三级甲等",
    "bed_count": 1000
  },
  "his_data": {...},
  "qc_data": {...},
  "insurance_data": {...}
}
```

### Excel 格式

支持的 worksheet：
- 医院基本信息
- HIS数据_科室
- HIS数据_医生
- HIS数据_处方
- 质控数据
- 医保数据

## 输出格式

报告支持以下格式：
- Markdown (.md)
- JSON (.json)
- HTML (.html)

命令行中使用 `-o` 参数指定输出文件路径，格式根据文件扩展名自动确定。
