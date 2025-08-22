from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from loguru import logger

from .deepseek_client import DeepSeekClient
from .legal_analyzer import LegalDocumentAnalyzer, LegalAnalysisResult
from .academic_analyzer import AcademicPaperAnalyzer, AcademicAnalysisResult
from .financial_analyzer import FinancialReportAnalyzer, FinancialAnalysisResult
from .config import get_settings

@dataclass
class EnhancedAnalysisResult:
    basic_analysis: Any  # 原始分析结果
    deepseek_analysis: str  # DeepSeek 深度分析
    summary: str  # DeepSeek 生成的摘要
    key_insights: List[str]  # 关键洞察
    questions: List[str]  # 生成的问题
    keywords: List[str]  # 提取的关键词
    document_type: str
    analysis_quality_score: float

class EnhancedDocumentAnalyzer:
    def __init__(self):
        self.settings = get_settings()
        
        # 初始化原有分析器
        self.legal_analyzer = LegalDocumentAnalyzer()
        self.academic_analyzer = AcademicPaperAnalyzer(self.settings.summarization_model)
        self.financial_analyzer = FinancialReportAnalyzer()
        
        # 初始化 DeepSeek 客户端
        self.deepseek_client = None
        if self.settings.deepseek_api_key and self.settings.use_deepseek:
            try:
                self.deepseek_client = DeepSeekClient(
                    api_key=self.settings.deepseek_api_key,
                    base_url=self.settings.deepseek_base_url
                )
                # 测试 API 连接
                if self.deepseek_client.check_api_status():
                    logger.info("DeepSeek API connected successfully")
                else:
                    logger.warning("DeepSeek API connection failed, falling back to basic analysis")
                    self.deepseek_client = None
            except Exception as e:
                logger.error(f"Failed to initialize DeepSeek client: {e}")
                self.deepseek_client = None

    def analyze_document(self, 
                        text: str, 
                        document_id: str, 
                        document_type: str,
                        analysis_focus: str = "comprehensive") -> EnhancedAnalysisResult:
        """
        执行增强的文档分析，结合传统方法和 DeepSeek 大模型
        """
        logger.info(f"Starting enhanced analysis for document {document_id}, type: {document_type}")
        
        # 1. 执行基础分析
        basic_analysis = self._run_basic_analysis(text, document_id, document_type)
        
        # 2. 使用 DeepSeek 进行深度分析（如果可用）
        deepseek_analysis = ""
        summary = ""
        key_insights = []
        questions = []
        keywords = []
        
        if self.deepseek_client:
            try:
                logger.info("Running DeepSeek enhanced analysis...")
                
                # DeepSeek 深度分析
                deepseek_analysis = self.deepseek_client.analyze_document_content(
                    text, document_type, analysis_focus
                )
                
                # 生成摘要
                summary = self.deepseek_client.summarize_text(text, max_length=300)
                
                # 提取关键词
                keywords = self.deepseek_client.extract_key_information(text, "keywords")
                
                # 生成问题
                questions = self.deepseek_client.generate_questions(text, num_questions=5)
                
                # 提取关键洞察
                key_insights = self._extract_key_insights(deepseek_analysis)
                
                logger.info("DeepSeek analysis completed successfully")
                
            except Exception as e:
                logger.error(f"DeepSeek analysis failed: {e}")
                # 回退到基础分析
                deepseek_analysis = "DeepSeek 分析暂时不可用，已提供基础分析结果。"
                summary = self._generate_fallback_summary(basic_analysis, document_type)
        else:
            logger.info("DeepSeek not available, using basic analysis only")
            summary = self._generate_fallback_summary(basic_analysis, document_type)
        
        # 3. 计算分析质量评分
        quality_score = self._calculate_analysis_quality(
            basic_analysis, deepseek_analysis, text
        )
        
        return EnhancedAnalysisResult(
            basic_analysis=basic_analysis,
            deepseek_analysis=deepseek_analysis,
            summary=summary,
            key_insights=key_insights,
            questions=questions,
            keywords=keywords,
            document_type=document_type,
            analysis_quality_score=quality_score
        )

    def _run_basic_analysis(self, text: str, document_id: str, document_type: str):
        """运行基础分析"""
        try:
            if document_type == "legal":
                return self.legal_analyzer.analyze_document(text, document_id)
            elif document_type == "academic":
                return self.academic_analyzer.analyze_document(text, document_id)
            elif document_type == "financial":
                return self.financial_analyzer.analyze_document(text, document_id)
            else:
                # 对于通用文档，我们可以创建一个简单的分析结果
                return self._create_general_analysis(text, document_id)
        except Exception as e:
            logger.error(f"Basic analysis failed: {e}")
            return None

    def _create_general_analysis(self, text: str, document_id: str):
        """为通用文档创建基础分析"""
        from dataclasses import dataclass
        
        @dataclass
        class GeneralAnalysis:
            document_id: str
            document_type: str = "general"
            word_count: int = 0
            summary: str = ""
        
        return GeneralAnalysis(
            document_id=document_id,
            word_count=len(text.split()),
            summary=text[:500] + "..." if len(text) > 500 else text
        )

    def _generate_fallback_summary(self, basic_analysis, document_type: str) -> str:
        """当 DeepSeek 不可用时生成后备摘要"""
        if not basic_analysis:
            return "文档分析完成，但生成摘要时出现问题。"
        
        try:
            if document_type == "legal" and hasattr(basic_analysis, 'summary'):
                return f"法律文档分析：{basic_analysis.summary}"
            elif document_type == "academic" and hasattr(basic_analysis, 'summary'):
                return f"学术论文分析：{basic_analysis.summary}"
            elif document_type == "financial" and hasattr(basic_analysis, 'summary'):
                return f"财务报告分析：{basic_analysis.summary}"
            else:
                return "文档已完成基础分析，请查看详细结果。"
        except:
            return "文档分析已完成。"

    def _extract_key_insights(self, deepseek_analysis: str) -> List[str]:
        """从 DeepSeek 分析中提取关键洞察"""
        if not deepseek_analysis:
            return []
        
        insights = []
        lines = deepseek_analysis.split('\n')
        
        # 查找包含关键词的重要句子
        insight_keywords = ['重要', '关键', '核心', '主要', '值得注意', '建议', '风险', '机会']
        
        for line in lines:
            line = line.strip()
            if (len(line) > 20 and 
                any(keyword in line for keyword in insight_keywords) and
                not line.startswith('请') and
                not line.startswith('以下')):
                insights.append(line)
        
        return insights[:10]  # 返回前10个洞察

    def _calculate_analysis_quality(self, basic_analysis, deepseek_analysis: str, text: str) -> float:
        """计算分析质量评分"""
        score = 50.0  # 基础分数
        
        # 基础分析质量
        if basic_analysis:
            score += 20
            
            # 检查基础分析的完整性
            if hasattr(basic_analysis, 'summary') and basic_analysis.summary:
                score += 10
            if hasattr(basic_analysis, 'key_clauses') and basic_analysis.key_clauses:
                score += 5
            if hasattr(basic_analysis, 'risks') and basic_analysis.risks:
                score += 5
        
        # DeepSeek 分析质量
        if deepseek_analysis and len(deepseek_analysis) > 100:
            score += 15
            
            # 检查分析深度
            if len(deepseek_analysis) > 500:
                score += 5
        
        # 文档长度加权
        word_count = len(text.split())
        if word_count > 1000:
            score += 5
        
        return min(100.0, score)

    def compare_documents(self, 
                         text1: str, 
                         text2: str, 
                         doc1_type: str, 
                         doc2_type: str) -> str:
        """比较两个文档"""
        if self.deepseek_client:
            try:
                return self.deepseek_client.compare_documents(text1, text2)
            except Exception as e:
                logger.error(f"Document comparison failed: {e}")
        
        return "文档比较功能暂时不可用。"

    def generate_report(self, analysis_result: EnhancedAnalysisResult) -> Dict[str, Any]:
        """生成完整的分析报告"""
        report = {
            "document_type": analysis_result.document_type,
            "analysis_quality_score": analysis_result.analysis_quality_score,
            "executive_summary": analysis_result.summary,
            "deepseek_analysis": analysis_result.deepseek_analysis,
            "key_insights": analysis_result.key_insights,
            "questions_for_consideration": analysis_result.questions,
            "keywords": analysis_result.keywords,
            "detailed_analysis": self._format_basic_analysis(analysis_result.basic_analysis),
            "recommendations": self._generate_recommendations(analysis_result)
        }
        
        return report

    def _format_basic_analysis(self, basic_analysis) -> Dict[str, Any]:
        """格式化基础分析结果"""
        if not basic_analysis:
            return {"error": "基础分析不可用"}
        
        try:
            # 将分析结果转换为字典格式
            if hasattr(basic_analysis, '__dict__'):
                return {k: str(v) for k, v in basic_analysis.__dict__.items()}
            else:
                return {"content": str(basic_analysis)}
        except:
            return {"content": "基础分析结果格式化失败"}

    def _generate_recommendations(self, analysis_result: EnhancedAnalysisResult) -> List[str]:
        """基于分析结果生成建议"""
        recommendations = []
        
        # 基于文档类型的通用建议
        if analysis_result.document_type == "legal":
            recommendations.extend([
                "建议咨询专业法律顾问进行详细审查",
                "关注识别出的风险条款，考虑修改或补充条款",
                "确保所有关键条款都符合当地法律法规"
            ])
        elif analysis_result.document_type == "academic":
            recommendations.extend([
                "建议深入研究论文提到的相关文献",
                "考虑论文方法论的适用性和局限性",
                "关注研究结论的实际应用价值"
            ])
        elif analysis_result.document_type == "financial":
            recommendations.extend([
                "建议结合行业基准进行对比分析",
                "关注现金流和债务情况的可持续性",
                "考虑宏观经济环境对财务表现的影响"
            ])
        
        # 基于质量评分的建议
        if analysis_result.analysis_quality_score < 70:
            recommendations.append("建议补充更多相关信息以提高分析完整性")
        
        return recommendations

    def get_analysis_statistics(self) -> Dict[str, Any]:
        """获取分析统计信息"""
        stats = {
            "deepseek_available": self.deepseek_client is not None,
            "supported_document_types": ["legal", "academic", "financial", "general"],
            "analysis_features": [
                "基础规则分析",
                "DeepSeek AI 深度分析",
                "智能摘要生成",
                "关键词提取",
                "问题生成",
                "文档比较"
            ]
        }
        
        if self.deepseek_client:
            try:
                stats["deepseek_status"] = "connected"
                stats["deepseek_model"] = self.settings.deepseek_model
            except:
                stats["deepseek_status"] = "connection_issue"
        else:
            stats["deepseek_status"] = "not_configured"
        
        return stats