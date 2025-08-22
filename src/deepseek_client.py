import requests
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import time
from loguru import logger

@dataclass
class DeepSeekResponse:
    content: str
    usage: Dict[str, int]
    model: str
    finish_reason: str

class DeepSeekClient:
    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
    def chat_completion(self, 
                       messages: List[Dict[str, str]], 
                       model: str = "deepseek-chat",
                       max_tokens: int = 4000,
                       temperature: float = 0.7,
                       stream: bool = False) -> DeepSeekResponse:
        """Send chat completion request to DeepSeek API"""
        
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": stream
        }
        
        try:
            response = requests.post(
                url, 
                headers=self.headers, 
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            
            if "choices" in result and len(result["choices"]) > 0:
                choice = result["choices"][0]
                return DeepSeekResponse(
                    content=choice["message"]["content"],
                    usage=result.get("usage", {}),
                    model=result.get("model", model),
                    finish_reason=choice.get("finish_reason", "stop")
                )
            else:
                raise ValueError("No valid response from DeepSeek API")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"DeepSeek API request failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Error processing DeepSeek response: {e}")
            raise

    def analyze_document_content(self, 
                               text: str, 
                               document_type: str,
                               analysis_focus: str = "comprehensive") -> str:
        """Use DeepSeek to analyze document content"""
        
        # Create analysis prompt based on document type
        if document_type == "legal":
            prompt = self._create_legal_analysis_prompt(text, analysis_focus)
        elif document_type == "academic":
            prompt = self._create_academic_analysis_prompt(text, analysis_focus)
        elif document_type == "financial":
            prompt = self._create_financial_analysis_prompt(text, analysis_focus)
        else:
            prompt = self._create_general_analysis_prompt(text, analysis_focus)
        
        messages = [
            {"role": "system", "content": "你是一个专业的文档分析专家，能够深入分析各种类型的文档内容。"},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, temperature=0.3)
        return response.content

    def _create_legal_analysis_prompt(self, text: str, focus: str) -> str:
        """Create legal document analysis prompt"""
        base_prompt = f"""
请对以下法律文档进行专业分析：

文档内容：
{text[:8000]}  # 限制长度避免超出token限制

请从以下角度进行分析：
1. 文档类型和性质
2. 关键条款识别和解释
3. 权利义务分析
4. 风险点识别
5. 合规性评估
6. 建议和注意事项

请提供详细的中文分析报告，重点关注：{focus}
"""
        return base_prompt

    def _create_academic_analysis_prompt(self, text: str, focus: str) -> str:
        """Create academic paper analysis prompt"""
        base_prompt = f"""
请对以下学术论文进行深度分析：

论文内容：
{text[:8000]}

请从以下角度进行分析：
1. 研究主题和问题
2. 研究方法和理论框架
3. 主要发现和贡献
4. 数据分析和结论
5. 研究局限性
6. 未来研究方向
7. 学术价值评估

请提供详细的中文分析报告，重点关注：{focus}
"""
        return base_prompt

    def _create_financial_analysis_prompt(self, text: str, focus: str) -> str:
        """Create financial report analysis prompt"""
        base_prompt = f"""
请对以下财务报告进行专业分析：

报告内容：
{text[:8000]}

请从以下角度进行分析：
1. 公司财务状况概览
2. 收入和盈利能力分析
3. 资产负债结构分析
4. 现金流量分析
5. 财务比率和指标
6. 风险因素识别
7. 投资价值评估
8. 管理层讨论要点

请提供详细的中文分析报告，重点关注：{focus}
"""
        return base_prompt

    def _create_general_analysis_prompt(self, text: str, focus: str) -> str:
        """Create general document analysis prompt"""
        base_prompt = f"""
请对以下文档进行综合分析：

文档内容：
{text[:8000]}

请从以下角度进行分析：
1. 文档主题和目的
2. 核心内容摘要
3. 关键信息提取
4. 逻辑结构分析
5. 重要观点和结论
6. 实用价值评估

请提供详细的中文分析报告，重点关注：{focus}
"""
        return base_prompt

    def summarize_text(self, text: str, max_length: int = 200) -> str:
        """Generate text summary using DeepSeek"""
        
        prompt = f"""
请为以下文本生成一个简洁的摘要，长度控制在{max_length}字以内：

文本内容：
{text[:6000]}

要求：
1. 保留核心信息
2. 语言简洁明了
3. 逻辑清晰
4. 突出重点
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的文本摘要专家。"},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, temperature=0.3)
        return response.content

    def extract_key_information(self, text: str, info_type: str) -> List[str]:
        """Extract specific types of information using DeepSeek"""
        
        if info_type == "keywords":
            prompt = f"""
从以下文本中提取10-15个最重要的关键词：

{text[:6000]}

请以Python列表格式返回关键词，例如：['关键词1', '关键词2', ...]
"""
        elif info_type == "entities":
            prompt = f"""
从以下文本中识别重要的实体信息（人名、机构名、地名、时间、金额等）：

{text[:6000]}

请以Python列表格式返回实体信息，例如：['实体1', '实体2', ...]
"""
        elif info_type == "topics":
            prompt = f"""
识别以下文本的主要话题和主题：

{text[:6000]}

请以Python列表格式返回主题，例如：['主题1', '主题2', ...]
"""
        else:
            prompt = f"""
从以下文本中提取{info_type}相关的信息：

{text[:6000]}

请以Python列表格式返回相关信息。
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的信息提取专家。请严格按照要求的格式返回结果。"},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = self.chat_completion(messages, temperature=0.1)
            
            # 尝试解析返回的列表格式
            content = response.content.strip()
            
            # 查找列表格式的内容
            import re
            list_match = re.search(r'\[(.*?)\]', content, re.DOTALL)
            if list_match:
                list_str = '[' + list_match.group(1) + ']'
                try:
                    result = eval(list_str)
                    if isinstance(result, list):
                        return result
                except:
                    pass
            
            # 如果无法解析为列表，则按行分割
            lines = [line.strip().strip('-').strip('•').strip() 
                    for line in content.split('\n') 
                    if line.strip() and not line.strip().startswith('请') and not line.strip().startswith('从')]
            
            return lines[:15]  # 限制返回数量
            
        except Exception as e:
            logger.error(f"Error extracting information: {e}")
            return []

    def compare_documents(self, doc1_text: str, doc2_text: str) -> str:
        """Compare two documents using DeepSeek"""
        
        prompt = f"""
请比较以下两个文档的异同：

文档1：
{doc1_text[:4000]}

文档2：
{doc2_text[:4000]}

请从以下角度进行比较分析：
1. 内容主题对比
2. 核心观点差异
3. 结构和组织方式
4. 信息完整性
5. 质量和准确性
6. 适用场景

请提供详细的中文比较分析报告。
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的文档比较分析专家。"},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, temperature=0.3)
        return response.content

    def generate_questions(self, text: str, num_questions: int = 5) -> List[str]:
        """Generate questions based on document content"""
        
        prompt = f"""
基于以下文档内容，生成{num_questions}个深入思考的问题：

文档内容：
{text[:6000]}

要求：
1. 问题应该深入且有思考价值
2. 涵盖文档的主要内容
3. 有助于理解和分析
4. 具有实际意义

请以Python列表格式返回问题，例如：['问题1?', '问题2?', ...]
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的问题生成专家。"},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = self.chat_completion(messages, temperature=0.5)
            
            # 解析问题列表
            content = response.content.strip()
            
            import re
            list_match = re.search(r'\[(.*?)\]', content, re.DOTALL)
            if list_match:
                list_str = '[' + list_match.group(1) + ']'
                try:
                    result = eval(list_str)
                    if isinstance(result, list):
                        return result
                except:
                    pass
            
            # 按行分割并清理
            lines = [line.strip().strip('-').strip('•').strip() 
                    for line in content.split('\n') 
                    if line.strip() and '?' in line]
            
            return lines[:num_questions]
            
        except Exception as e:
            logger.error(f"Error generating questions: {e}")
            return []

    def check_api_status(self) -> bool:
        """Check if DeepSeek API is accessible"""
        try:
            messages = [{"role": "user", "content": "Hello"}]
            response = self.chat_completion(messages, max_tokens=10)
            return True
        except Exception as e:
            logger.error(f"DeepSeek API check failed: {e}")
            return False