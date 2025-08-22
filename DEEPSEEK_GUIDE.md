# 🤖 DeepSeek 集成指南 / DeepSeek Integration Guide

本指南详细说明如何配置和使用 DeepSeek 大模型来增强文档分析功能。

This guide provides detailed instructions on configuring and using DeepSeek LLM for enhanced document analysis.

## 🌟 DeepSeek 功能特色 / DeepSeek Features

### 🧠 智能分析能力 / Intelligent Analysis Capabilities
- **深度内容理解** / Deep content comprehension
- **多语言支持** / Multi-language support  
- **上下文感知** / Context-aware analysis
- **专业领域知识** / Domain-specific expertise

### 📊 分析类型 / Analysis Types
- **法律文档** / Legal documents - 条款解析、风险评估、合规检查
- **学术论文** / Academic papers - 研究方法分析、核心观点提取
- **财务报告** / Financial reports - 财务指标解读、趋势分析
- **通用文档** / General documents - 内容摘要、关键信息提取

## ⚙️ 配置步骤 / Configuration Steps

### 1. 获取 DeepSeek API 密钥 / Get DeepSeek API Key

1. 访问 [DeepSeek 官网](https://www.deepseek.com/)
2. 注册账户并获取 API 密钥
3. 记录您的 API 密钥（通常以 `sk-` 开头）

### 2. 配置环境变量 / Configure Environment Variables

编辑 `.env` 文件，添加以下配置：

```bash
# DeepSeek 配置 / DeepSeek Configuration
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat

# DeepSeek 分析设置 / DeepSeek Analysis Settings
USE_DEEPSEEK=True
DEEPSEEK_MAX_TOKENS=4000
DEEPSEEK_TEMPERATURE=0.7
```

### 3. 测试配置 / Test Configuration

运行测试脚本验证配置：

```bash
python test_deepseek.py
```

预期输出：
```
🧪 DeepSeek 集成测试
==================================================
1️⃣ 配置测试
⚙️ 测试配置...
📋 当前配置:
  DeepSeek API Key: 已配置
  ...

2️⃣ DeepSeek 连接测试
🔍 测试 DeepSeek API 连接...
✅ DeepSeek API 连接成功!

...

🎉 所有测试通过! DeepSeek 集成正常工作
```

## 🚀 使用方法 / Usage Methods

### 🌐 Web 界面使用 / Web Interface Usage

1. **启动应用** / Start application:
```bash
streamlit run app.py
```

2. **访问 AI 智能分析页面** / Navigate to AI Enhanced Analysis:
   - 打开浏览器访问 `http://localhost:8501`
   - 在侧边栏选择 "🤖 AI智能分析 / AI Enhanced Analysis"

3. **上传和分析文档** / Upload and analyze documents:
   - 先在 "文档上传" 页面上传文档
   - 回到 AI 智能分析页面
   - 选择已上传的文档
   - 选择分析重点（comprehensive, summary, key_points, risks, opportunities）
   - 点击 "🚀 开始AI智能分析"

4. **查看分析结果** / View analysis results:
   - **智能摘要** / AI Summary - DeepSeek 生成的文档摘要
   - **深度分析** / Deep Analysis - 详细的专业分析
   - **关键洞察** / Key Insights - 重要发现和观点
   - **关键词** / Keywords - 自动提取的关键术语
   - **思考问题** / Questions - AI 生成的思考问题

### 🔌 API 使用 / API Usage

1. **启动 API 服务器** / Start API server:
```bash
python api.py
```

2. **上传文档** / Upload document:
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_document.pdf" \
  -F "document_type=legal"
```

3. **AI 智能分析** / AI Enhanced Analysis:
```bash
curl -X POST "http://localhost:8000/analyze/enhanced/{document_id}" \
  -H "Content-Type: application/json" \
  -d '{"analysis_focus": "comprehensive"}'
```

4. **其他 DeepSeek 功能** / Other DeepSeek Features:

**文档摘要** / Document Summary:
```bash
curl -X POST "http://localhost:8000/analyze/summarize/{document_id}" \
  -H "Content-Type: application/json" \
  -d '{"max_length": 300}'
```

**关键词提取** / Keyword Extraction:
```bash
curl -X POST "http://localhost:8000/analyze/extract/{document_id}" \
  -H "Content-Type: application/json" \
  -d '{"info_type": "keywords"}'
```

**文档对比** / Document Comparison:
```bash
curl -X POST "http://localhost:8000/compare/documents" \
  -H "Content-Type: application/json" \
  -d '{"document_id1": "doc1_id", "document_id2": "doc2_id"}'
```

### 📝 Python 脚本使用 / Python Script Usage

运行示例脚本：
```bash
python example_usage.py
```

或者在您的代码中使用：

```python
from src.enhanced_analyzer import EnhancedDocumentAnalyzer

# 创建增强分析器
analyzer = EnhancedDocumentAnalyzer()

# 执行分析
result = analyzer.analyze_document(
    text="您的文档内容...",
    document_id="doc_123",
    document_type="legal",
    analysis_focus="comprehensive"
)

# 查看结果
print(f"AI摘要: {result.summary}")
print(f"关键词: {result.keywords}")
print(f"深度分析: {result.deepseek_analysis}")
```

## 🎯 分析重点选项 / Analysis Focus Options

| 选项 / Option | 说明 / Description |
|---------------|-------------------|
| `comprehensive` | 全面分析 - 涵盖所有方面的深度分析 |
| `summary` | 摘要分析 - 重点生成内容摘要和核心观点 |
| `key_points` | 要点分析 - 提取关键信息和重要细节 |
| `risks` | 风险分析 - 识别潜在风险和问题 |
| `opportunities` | 机会分析 - 发现机会和改进建议 |

## 📊 输出格式 / Output Format

### 增强分析结果 / Enhanced Analysis Result

```json
{
  "document_type": "legal",
  "analysis_quality_score": 85.5,
  "summary": "AI生成的智能摘要...",
  "deepseek_analysis": "DeepSeek深度分析内容...",
  "key_insights": [
    "关键洞察1",
    "关键洞察2"
  ],
  "keywords": [
    "关键词1",
    "关键词2"
  ],
  "questions": [
    "思考问题1?",
    "思考问题2?"
  ],
  "basic_analysis": {
    "summary": "基础分析摘要",
    "compliance_score": 75.0
  }
}
```

## 🔧 高级配置 / Advanced Configuration

### 性能调优 / Performance Tuning

```bash
# 在 .env 文件中调整参数 / Adjust parameters in .env file

# 降低温度参数以获得更确定的结果 / Lower temperature for more deterministic results
DEEPSEEK_TEMPERATURE=0.3

# 增加最大token数以获得更详细的分析 / Increase max tokens for more detailed analysis
DEEPSEEK_MAX_TOKENS=6000

# 针对特定用例选择模型 / Choose model for specific use cases
DEEPSEEK_MODEL=deepseek-chat
```

### 自定义提示词 / Custom Prompts

您可以修改 `src/deepseek_client.py` 中的提示词模板来定制分析行为：

```python
def _create_legal_analysis_prompt(self, text: str, focus: str) -> str:
    # 自定义法律文档分析提示词
    custom_prompt = f"""
    请作为专业的法律顾问，对以下文档进行分析：
    
    文档内容：{text[:8000]}
    
    分析要求：
    1. 重点关注：{focus}
    2. 请提供专业的法律意见
    3. 识别潜在的法律风险
    ...
    """
    return custom_prompt
```

## ⚠️ 注意事项 / Important Notes

### 数据安全 / Data Security
- **本地处理** / Local processing - 文档在本地处理，仅分析内容发送给 DeepSeek
- **API 密钥保护** / API key protection - 请妥善保管您的 DeepSeek API 密钥
- **敏感信息** / Sensitive information - 对于高度敏感的文档，建议谨慎使用云端AI服务

### 使用限制 / Usage Limitations
- **API 配额** / API quota - 请注意 DeepSeek API 的使用配额和限制
- **文档大小** / Document size - 大型文档会被自动截断以适应 token 限制
- **网络连接** / Network connection - 需要稳定的网络连接访问 DeepSeek API

### 最佳实践 / Best Practices
1. **分批处理** / Batch processing - 对于大量文档，建议分批处理
2. **缓存结果** / Cache results - 避免重复分析相同内容
3. **监控使用** / Monitor usage - 定期检查 API 使用情况
4. **备份方案** / Fallback options - 配置传统分析作为备选方案

## 🆘 故障排除 / Troubleshooting

### 常见问题 / Common Issues

**1. API 连接失败 / API Connection Failed**
```
❌ DeepSeek API 连接失败
```
解决方案 / Solution:
- 检查 API 密钥是否正确
- 确认网络连接正常
- 验证 DeepSeek 服务状态

**2. 分析结果为空 / Empty Analysis Results**
```
DeepSeek 分析暂时不可用，已提供基础分析结果。
```
解决方案 / Solution:
- 检查 `USE_DEEPSEEK=True` 设置
- 验证 API 密钥配置
- 查看系统日志了解详细错误

**3. Token 限制错误 / Token Limit Error**
```
Request entity too large
```
解决方案 / Solution:
- 减少 `DEEPSEEK_MAX_TOKENS` 设置
- 使用较短的文档进行测试
- 调整文档分块大小

### 调试模式 / Debug Mode

启用详细日志：
```bash
LOG_LEVEL=DEBUG python app.py
```

查看 DeepSeek 请求详情：
```python
import logging
logging.getLogger("src.deepseek_client").setLevel(logging.DEBUG)
```

## 📞 获取帮助 / Get Help

- **查看日志** / Check logs - 应用会在控制台输出详细的错误信息
- **运行测试** / Run tests - 使用 `python test_deepseek.py` 诊断问题
- **查看示例** / Check examples - 参考 `example_usage.py` 了解正确用法
- **社区支持** / Community support - 在项目 GitHub 仓库创建 Issue

---

**最后更新 / Last Updated:** 2024年1月 / January 2024  
**版本 / Version:** 1.0.0 with DeepSeek Integration