import streamlit as st
import os
import tempfile
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, Any
from datetime import datetime

from src.config import get_settings, ensure_directories
from src.document_processor import DocumentProcessor
from src.knowledge_base import KnowledgeBase
from src.legal_analyzer import LegalDocumentAnalyzer
from src.academic_analyzer import AcademicPaperAnalyzer
from src.financial_analyzer import FinancialReportAnalyzer
from src.enhanced_analyzer import EnhancedDocumentAnalyzer

# Page configuration
st.set_page_config(
    page_title="Document Analysis System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "documents" not in st.session_state:
    st.session_state.documents = {}
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = {}

@st.cache_resource
def load_components():
    """Load and cache system components"""
    print("Loading components")
    st.session_state.components = {}
    settings = get_settings()
    ensure_directories()
    
    processor = DocumentProcessor(settings.upload_dir, settings.processed_dir)
    kb = KnowledgeBase(settings.chroma_db_path, settings.embedding_model)
    legal_analyzer = LegalDocumentAnalyzer()
    academic_analyzer = AcademicPaperAnalyzer(settings.summarization_model)
    financial_analyzer = FinancialReportAnalyzer()
    enhanced_analyzer = EnhancedDocumentAnalyzer()
    print("loading components finished")
    
    return processor, kb, legal_analyzer, academic_analyzer, financial_analyzer, enhanced_analyzer

def main():
    """Main application"""
    st.title("📊 长文本处理与分析系统")
#    st.subtitle("Document Analysis System")
    
    # Load components
    processor, kb, legal_analyzer, academic_analyzer, financial_analyzer, enhanced_analyzer = load_components()
    
    # Sidebar navigation
    st.sidebar.title("导航 / Navigation")
    page = st.sidebar.selectbox(
        "选择功能 / Select Function",
        [
            "📤 文档上传 / Upload",
            "🤖 AI智能分析 / AI Enhanced Analysis",
            "⚖️ 法律文档分析 / Legal Analysis",
            "🎓 学术论文摘要 / Academic Summary",
            "💰 财报分析 / Financial Analysis",
            "🔍 知识库搜索 / Knowledge Search",
            "📊 系统统计 / Statistics"
        ]
    )
    
    if page == "📤 文档上传 / Upload":
        document_upload_page(processor, kb)
    elif page == "🤖 AI智能分析 / AI Enhanced Analysis":
        enhanced_analysis_page(enhanced_analyzer, processor, kb)
    elif page == "⚖️ 法律文档分析 / Legal Analysis":
        legal_analysis_page(legal_analyzer, processor, kb)
    elif page == "🎓 学术论文摘要 / Academic Summary":
        academic_analysis_page(academic_analyzer, processor, kb)
    elif page == "💰 财报分析 / Financial Analysis":
        financial_analysis_page(financial_analyzer, processor, kb)
    elif page == "🔍 知识库搜索 / Knowledge Search":
        knowledge_search_page(kb)
    elif page == "📊 系统统计 / Statistics":
        statistics_page(kb)

def document_upload_page(processor, kb):
    """Document upload and processing page"""
    st.header("📤 文档上传 / Document Upload")
    
    # File upload
    uploaded_files = st.file_uploader(
        "选择文档 / Choose documents",
        type=['pdf', 'docx', 'txt', 'xlsx'],
        accept_multiple_files=True,
        help="支持的格式：PDF, DOCX, TXT, XLSX / Supported formats: PDF, DOCX, TXT, XLSX"
    )
    
    # Document type selection
    doc_type = st.selectbox(
        "文档类型 / Document Type",
        ["general", "legal", "academic", "financial"],
        help="选择文档类型以获得更准确的分析 / Select document type for better analysis"
    )
    
    if uploaded_files:
        for uploaded_file in uploaded_files:
            st.write(f"**文件名 / Filename:** {uploaded_file.name}")
            st.write(f"**文件大小 / File size:** {uploaded_file.size:,} bytes")
            
            if st.button(f"处理 {uploaded_file.name} / Process {uploaded_file.name}"):
                process_uploaded_file(uploaded_file, doc_type, processor, kb)

def process_uploaded_file(uploaded_file, doc_type, processor, kb):
    """Process uploaded file"""
    with st.spinner(f"处理文档 {uploaded_file.name}... / Processing document {uploaded_file.name}..."):
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_file_path = tmp_file.name
            
            # Process document
            metadata = processor.process_document(tmp_file_path)
            
            # Create chunks
            chunks = processor.chunk_document(metadata.id)
            
            # Add to knowledge base
            success = kb.add_document(metadata, chunks, doc_type)
            
            if success:
                # Store in session state
                st.session_state.documents[metadata.id] = {
                    "metadata": metadata,
                    "type": doc_type,
                    "upload_time": datetime.now()
                }
                
                st.success(f"✅ 文档处理成功！/ Document processed successfully!")
                st.write(f"**文档ID / Document ID:** {metadata.id}")
                st.write(f"**页数 / Pages:** {metadata.page_count or 'N/A'}")
                st.write(f"**字数 / Word count:** {metadata.word_count or 'N/A'}")
                st.write(f"**分块数量 / Chunks created:** {len(chunks)}")
            else:
                st.error("❌ 文档处理失败 / Document processing failed")
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
        except Exception as e:
            st.error(f"❌ 处理错误 / Processing error: {str(e)}")

def legal_analysis_page(legal_analyzer, processor, kb):
    """Legal document analysis page"""
    st.header("⚖️ 法律文档分析 / Legal Document Analysis")
    
    # Get legal documents
    legal_docs = get_documents_by_type("legal")
    
    if not legal_docs:
        st.warning("⚠️ 没有找到法律文档。请先上传法律文档。/ No legal documents found. Please upload legal documents first.")
        return
    
    # Document selection
    doc_options = {f"{doc['metadata'].filename} ({doc_id[:8]})": doc_id for doc_id, doc in legal_docs.items()}
    selected_doc_name = st.selectbox("选择文档 / Select document", list(doc_options.keys()))
    
    if selected_doc_name:
        doc_id = doc_options[selected_doc_name]
        
        if st.button("分析法律文档 / Analyze Legal Document"):
            analyze_legal_document(doc_id, legal_analyzer, processor)

def analyze_legal_document(doc_id, legal_analyzer, processor):
    """Analyze legal document"""
    with st.spinner("分析法律文档... / Analyzing legal document..."):
        try:
            # Get document text
            text = processor.get_document_text(doc_id)
            
            if not text:
                st.error("❌ 无法读取文档内容 / Cannot read document content")
                return
            
            # Perform analysis
            result = legal_analyzer.analyze_document(text, doc_id)
            
            # Store result
            st.session_state.analysis_results[doc_id] = result
            
            # Display results
            display_legal_analysis_results(result)
            
        except Exception as e:
            st.error(f"❌ 分析错误 / Analysis error: {str(e)}")

def display_legal_analysis_results(result):
    """Display legal analysis results"""
    st.success("✅ 法律文档分析完成 / Legal analysis completed")
    
    # Summary
    st.subheader("📋 分析摘要 / Analysis Summary")
    st.write(result.summary)
    
    # Compliance score
    col1, col2 = st.columns(2)
    with col1:
        st.metric("合规评分 / Compliance Score", f"{result.compliance_score:.1f}/100")
    
    # Key clauses
    st.subheader("📝 关键条款 / Key Clauses")
    if result.key_clauses:
        for clause in result.key_clauses[:10]:  # Show top 10
            with st.expander(f"{clause.clause_type.replace('_', ' ').title()} - {clause.importance.upper()}"):
                st.write(f"**内容 / Content:** {clause.content}")
                st.write(f"**置信度 / Confidence:** {clause.confidence:.2f}")
    else:
        st.write("未发现关键条款 / No key clauses found")
    
    # Risks
    st.subheader("⚠️ 风险因素 / Risk Factors")
    if result.risks:
        risk_df = pd.DataFrame([
            {"Level": risk["level"], "Keyword": risk["keyword"], "Description": risk["description"]}
            for risk in result.risks[:10]
        ])
        st.dataframe(risk_df)
    else:
        st.write("未发现风险因素 / No risk factors identified")
    
    # Entities
    st.subheader("🏢 实体识别 / Entity Recognition")
    if result.entities:
        entity_df = pd.DataFrame([
            {"Text": ent["text"], "Type": ent["label"], "Description": ent.get("description", "")}
            for ent in result.entities[:20]
        ])
        st.dataframe(entity_df)

def academic_analysis_page(academic_analyzer, processor, kb):
    """Academic paper analysis page"""
    st.header("🎓 学术论文摘要 / Academic Paper Summary")
    
    # Get academic documents
    academic_docs = get_documents_by_type("academic")
    
    if not academic_docs:
        st.warning("⚠️ 没有找到学术文档。请先上传学术论文。/ No academic documents found. Please upload academic papers first.")
        return
    
    # Document selection
    doc_options = {f"{doc['metadata'].filename} ({doc_id[:8]})": doc_id for doc_id, doc in academic_docs.items()}
    selected_doc_name = st.selectbox("选择文档 / Select document", list(doc_options.keys()))
    
    if selected_doc_name:
        doc_id = doc_options[selected_doc_name]
        
        if st.button("分析学术论文 / Analyze Academic Paper"):
            analyze_academic_document(doc_id, academic_analyzer, processor)

def analyze_academic_document(doc_id, academic_analyzer, processor):
    """Analyze academic document"""
    with st.spinner("分析学术论文... / Analyzing academic paper..."):
        try:
            # Get document text
            text = processor.get_document_text(doc_id)
            
            if not text:
                st.error("❌ 无法读取文档内容 / Cannot read document content")
                return
            
            # Perform analysis
            result = academic_analyzer.analyze_document(text, doc_id)
            
            # Store result
            st.session_state.analysis_results[doc_id] = result
            
            # Display results
            display_academic_analysis_results(result)
            
        except Exception as e:
            st.error(f"❌ 分析错误 / Analysis error: {str(e)}")

def display_academic_analysis_results(result):
    """Display academic analysis results"""
    st.success("✅ 学术论文分析完成 / Academic analysis completed")
    
    # Basic information
    st.subheader("📄 基本信息 / Basic Information")
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**标题 / Title:** {result.title}")
        st.write(f"**作者 / Authors:** {', '.join(result.authors) if result.authors else 'Not found'}")
    with col2:
        st.write(f"**学术水平 / Academic Level:** {result.academic_level}")
        st.write(f"**可读性评分 / Readability Score:** {result.readability_score:.1f}/100")
    
    # Abstract
    if result.abstract:
        st.subheader("📝 摘要 / Abstract")
        st.write(result.abstract)
    
    # Sections
    st.subheader("📚 论文结构 / Paper Structure")
    if result.sections:
        section_df = pd.DataFrame([
            {"Section": section.section_type.replace('_', ' ').title(), 
             "Word Count": section.word_count,
             "Content Preview": section.content[:100] + "..." if len(section.content) > 100 else section.content}
            for section in result.sections
        ])
        st.dataframe(section_df)
    
    # Keywords
    if result.keywords:
        st.subheader("🔑 关键词 / Keywords")
        st.write(", ".join(result.keywords))
    
    # Summary
    st.subheader("📋 智能摘要 / Intelligent Summary")
    st.write(result.summary)

def financial_analysis_page(financial_analyzer, processor, kb):
    """Financial analysis page"""
    st.header("💰 财报分析 / Financial Analysis")
    
    # Get financial documents
    financial_docs = get_documents_by_type("financial")
    
    if not financial_docs:
        st.warning("⚠️ 没有找到财务文档。请先上传财务报告。/ No financial documents found. Please upload financial reports first.")
        return
    
    # Document selection
    doc_options = {f"{doc['metadata'].filename} ({doc_id[:8]})": doc_id for doc_id, doc in financial_docs.items()}
    selected_doc_name = st.selectbox("选择文档 / Select document", list(doc_options.keys()))
    
    if selected_doc_name:
        doc_id = doc_options[selected_doc_name]
        
        if st.button("分析财务报告 / Analyze Financial Report"):
            analyze_financial_document(doc_id, financial_analyzer, processor)

def analyze_financial_document(doc_id, financial_analyzer, processor):
    """Analyze financial document"""
    with st.spinner("分析财务报告... / Analyzing financial report..."):
        try:
            # Get document text
            text = processor.get_document_text(doc_id)
            
            if not text:
                st.error("❌ 无法读取文档内容 / Cannot read document content")
                return
            
            # Perform analysis
            result = financial_analyzer.analyze_document(text, doc_id)
            
            # Store result
            st.session_state.analysis_results[doc_id] = result
            
            # Display results
            display_financial_analysis_results(result)
            
        except Exception as e:
            st.error(f"❌ 分析错误 / Analysis error: {str(e)}")

def display_financial_analysis_results(result):
    """Display financial analysis results"""
    st.success("✅ 财务分析完成 / Financial analysis completed")
    
    # Company information
    st.subheader("🏢 公司信息 / Company Information")
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**公司名称 / Company:** {result.company_name}")
        st.write(f"**报告期间 / Period:** {result.reporting_period}")
    with col2:
        st.metric("财务健康评分 / Health Score", f"{result.financial_health_score:.1f}/100")
    
    # Key metrics
    st.subheader("📊 关键指标 / Key Metrics")
    if result.key_metrics:
        metrics_data = []
        for metric in result.key_metrics:
            metrics_data.append({
                "Metric": metric.name.replace('_', ' ').title(),
                "Value": f"{metric.currency} {metric.value:,.0f}",
                "Category": metric.category
            })
        
        metrics_df = pd.DataFrame(metrics_data)
        st.dataframe(metrics_df)
        
        # Visualization
        if len(result.key_metrics) > 1:
            fig = px.bar(
                metrics_df, 
                x="Metric", 
                y=[float(str(v).split()[1].replace(',', '')) for v in metrics_df["Value"]], 
                title="关键财务指标 / Key Financial Metrics"
            )
            st.plotly_chart(fig)
    
    # Financial ratios
    st.subheader("📈 财务比率 / Financial Ratios")
    if result.financial_ratios:
        ratios_data = []
        for ratio in result.financial_ratios:
            ratios_data.append({
                "Ratio": ratio.name,
                "Value": f"{ratio.value:.2f}",
                "Status": ratio.status,
                "Benchmark": ratio.benchmark or "N/A"
            })
        
        ratios_df = pd.DataFrame(ratios_data)
        st.dataframe(ratios_df)
    
    # Risk factors
    if result.risk_factors:
        st.subheader("⚠️ 风险因素 / Risk Factors")
        for risk in result.risk_factors:
            st.warning(f"⚠️ {risk}")
    
    # Summary
    st.subheader("📋 分析摘要 / Analysis Summary")
    st.write(result.summary)

def knowledge_search_page(kb):
    """Knowledge base search page"""
    st.header("🔍 知识库搜索 / Knowledge Base Search")
    
    # Search interface
    query = st.text_input("输入搜索查询 / Enter search query", placeholder="例如：合同条款、研究方法、财务指标")
    
    col1, col2 = st.columns(2)
    with col1:
        search_type = st.selectbox(
            "搜索范围 / Search scope",
            ["all", "legal", "academic", "financial", "general"]
        )
    with col2:
        num_results = st.number_input("结果数量 / Number of results", min_value=1, max_value=20, value=5)
    
    if query and st.button("搜索 / Search"):
        with st.spinner("搜索中... / Searching..."):
            results = kb.search_similar(query, search_type, num_results)
            
            if results:
                st.success(f"找到 {len(results)} 个结果 / Found {len(results)} results")
                
                for i, result in enumerate(results):
                    with st.expander(f"结果 {i+1} / Result {i+1} - 相似度: {1-result['distance']:.3f}"):
                        st.write(f"**文档 / Document:** {result['metadata'].get('filename', 'Unknown')}")
                        st.write(f"**类型 / Type:** {result['metadata'].get('document_type', 'Unknown')}")
                        st.write(f"**内容 / Content:**")
                        st.write(result["content"])
            else:
                st.warning("未找到相关结果 / No relevant results found")

def statistics_page(kb):
    """System statistics page"""
    st.header("📊 系统统计 / System Statistics")
    
    # Get knowledge base stats
    stats = kb.get_collection_stats()
    
    # Display stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("法律文档 / Legal", stats.get("legal", 0))
    with col2:
        st.metric("学术论文 / Academic", stats.get("academic", 0))
    with col3:
        st.metric("财务报告 / Financial", stats.get("financial", 0))
    with col4:
        st.metric("通用文档 / General", stats.get("general", 0))
    
    # Visualization
    if any(stats.values()):
        fig = px.pie(
            values=list(stats.values()),
            names=[f"{k.title()} Documents" for k in stats.keys()],
            title="文档类型分布 / Document Type Distribution"
        )
        st.plotly_chart(fig)
    
    # Document list
    st.subheader("📄 已上传文档 / Uploaded Documents")
    if st.session_state.documents:
        docs_data = []
        for doc_id, doc_info in st.session_state.documents.items():
            docs_data.append({
                "ID": doc_id[:8],
                "Filename": doc_info["metadata"].filename,
                "Type": doc_info["type"],
                "Size": f"{doc_info['metadata'].file_size:,} bytes",
                "Upload Time": doc_info["upload_time"].strftime("%Y-%m-%d %H:%M")
            })
        
        docs_df = pd.DataFrame(docs_data)
        st.dataframe(docs_df)
    else:
        st.write("暂无已上传的文档 / No uploaded documents")

def enhanced_analysis_page(enhanced_analyzer, processor, kb):
    """AI Enhanced analysis page with DeepSeek integration"""
    st.header("🤖 AI智能分析 / AI Enhanced Analysis")
    st.write("使用 DeepSeek 大模型进行深度文档分析 / Deep document analysis using DeepSeek LLM")
    
    # 显示系统状态
    stats = enhanced_analyzer.get_analysis_statistics()
    
    col1, col2 = st.columns(2)
    with col1:
        if stats["deepseek_available"]:
            st.success("✅ DeepSeek AI 已连接 / DeepSeek AI Connected")
        else:
            st.warning("⚠️ DeepSeek AI 未配置 / DeepSeek AI Not Configured")
    
    with col2:
        st.info(f"📊 支持的文档类型 / Supported Types: {len(stats['supported_document_types'])}")
    
    # 获取所有文档
    all_docs = st.session_state.documents
    
    if not all_docs:
        st.warning("⚠️ 没有找到文档。请先上传文档。/ No documents found. Please upload documents first.")
        return
    
    # 文档选择
    doc_options = {f"{doc['metadata'].filename} ({doc['type']}) - {doc_id[:8]}": doc_id 
                   for doc_id, doc in all_docs.items()}
    selected_doc_name = st.selectbox("选择文档 / Select document", list(doc_options.keys()))
    
    if selected_doc_name:
        doc_id = doc_options[selected_doc_name]
        doc_info = all_docs[doc_id]
        
        # 分析选项
        st.subheader("🔧 分析选项 / Analysis Options")
        
        col1, col2 = st.columns(2)
        with col1:
            analysis_focus = st.selectbox(
                "分析重点 / Analysis Focus",
                ["comprehensive", "summary", "key_points", "risks", "opportunities"],
                help="选择分析的重点方向 / Select analysis focus"
            )
        
        with col2:
            include_comparison = st.checkbox("包含对比分析 / Include Comparative Analysis")
        
        # 开始分析
        if st.button("🚀 开始AI智能分析 / Start AI Enhanced Analysis", type="primary"):
            perform_enhanced_analysis(doc_id, doc_info, analysis_focus, enhanced_analyzer, processor, include_comparison)

def perform_enhanced_analysis(doc_id, doc_info, analysis_focus, enhanced_analyzer, processor, include_comparison):
    """执行增强分析"""
    with st.spinner("🤖 AI正在深度分析文档... / AI is performing deep document analysis..."):
        try:
            # 获取文档文本
            text = processor.get_document_text(doc_id)
            
            if not text:
                st.error("❌ 无法读取文档内容 / Cannot read document content")
                return
            
            # 执行增强分析
            result = enhanced_analyzer.analyze_document(
                text, doc_id, doc_info["type"], analysis_focus
            )
            
            # 存储结果
            st.session_state.analysis_results[f"{doc_id}_enhanced"] = result
            
            # 显示结果
            display_enhanced_analysis_results(result, include_comparison)
            
        except Exception as e:
            st.error(f"❌ 分析错误 / Analysis error: {str(e)}")

def display_enhanced_analysis_results(result, include_comparison=False):
    """显示增强分析结果"""
    st.success("✅ AI智能分析完成 / AI Enhanced Analysis Completed")
    
    # 分析质量指标
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("分析质量评分 / Quality Score", f"{result.analysis_quality_score:.1f}/100")
    with col2:
        st.metric("文档类型 / Document Type", result.document_type.upper())
    with col3:
        st.metric("关键词数量 / Keywords Count", len(result.keywords))
    
    # AI 智能摘要
    st.subheader("📝 AI智能摘要 / AI Smart Summary")
    if result.summary:
        st.write(result.summary)
    else:
        st.write("摘要生成失败 / Summary generation failed")
    
    # DeepSeek 深度分析
    if result.deepseek_analysis:
        st.subheader("🧠 DeepSeek 深度分析 / DeepSeek Deep Analysis")
        with st.expander("查看完整分析 / View Full Analysis", expanded=True):
            st.write(result.deepseek_analysis)
    
    # 关键洞察
    if result.key_insights:
        st.subheader("💡 关键洞察 / Key Insights")
        for i, insight in enumerate(result.key_insights, 1):
            st.write(f"**{i}.** {insight}")
    
    # 关键词云
    if result.keywords:
        st.subheader("🔑 关键词 / Keywords")
        
        # 创建简单的关键词展示
        keywords_text = " • ".join(result.keywords)
        st.write(keywords_text)
        
        # 如果有plotly，可以创建词云
        if len(result.keywords) > 3:
            try:
                import plotly.express as px
                import pandas as pd
                
                # 创建关键词频率图
                keyword_df = pd.DataFrame({
                    'keyword': result.keywords[:10],
                    'importance': list(range(len(result.keywords), max(0, len(result.keywords)-10), -1))
                })
                
                fig = px.bar(
                    keyword_df, 
                    x='importance', 
                    y='keyword',
                    orientation='h',
                    title="关键词重要性 / Keyword Importance"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            except:
                pass
    
    # 思考问题
    if result.questions:
        st.subheader("🤔 思考问题 / Questions for Consideration")
        for i, question in enumerate(result.questions, 1):
            st.write(f"**Q{i}:** {question}")
    
    # 详细分析结果
    st.subheader("📊 详细分析结果 / Detailed Analysis Results")
    
    # 创建标签页
    tab1, tab2, tab3 = st.tabs(["基础分析 / Basic Analysis", "技术细节 / Technical Details", "建议事项 / Recommendations"])
    
    with tab1:
        if result.basic_analysis:
            # 显示基础分析的关键信息
            if hasattr(result.basic_analysis, 'summary'):
                st.write(f"**基础摘要 / Basic Summary:** {result.basic_analysis.summary}")
            
            if hasattr(result.basic_analysis, 'compliance_score'):
                st.metric("合规评分 / Compliance Score", f"{result.basic_analysis.compliance_score:.1f}/100")
            
            if hasattr(result.basic_analysis, 'financial_health_score'):
                st.metric("财务健康评分 / Financial Health Score", f"{result.basic_analysis.financial_health_score:.1f}/100")
            
            if hasattr(result.basic_analysis, 'readability_score'):
                st.metric("可读性评分 / Readability Score", f"{result.basic_analysis.readability_score:.1f}/100")
    
    with tab2:
        st.json({
            "analysis_type": result.document_type,
            "quality_score": result.analysis_quality_score,
            "keywords_count": len(result.keywords),
            "insights_count": len(result.key_insights),
            "questions_count": len(result.questions)
        })
    
    with tab3:
        # 基于分析结果生成建议
        recommendations = generate_smart_recommendations(result)
        for i, rec in enumerate(recommendations, 1):
            st.write(f"**{i}.** {rec}")
    
    # 导出选项
    st.subheader("📥 导出分析报告 / Export Analysis Report")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📄 导出为文本 / Export as Text"):
            export_text = generate_text_report(result)
            st.download_button(
                label="下载文本报告 / Download Text Report",
                data=export_text,
                file_name=f"analysis_report_{result.basic_analysis.document_id if result.basic_analysis else 'unknown'}.txt",
                mime="text/plain"
            )
    
    with col2:
        if st.button("📊 导出为JSON / Export as JSON"):
            import json
            report_data = {
                "document_type": result.document_type,
                "quality_score": result.analysis_quality_score,
                "summary": result.summary,
                "keywords": result.keywords,
                "insights": result.key_insights,
                "questions": result.questions,
                "deepseek_analysis": result.deepseek_analysis
            }
            
            st.download_button(
                label="下载JSON报告 / Download JSON Report",
                data=json.dumps(report_data, ensure_ascii=False, indent=2),
                file_name=f"analysis_report_{result.basic_analysis.document_id if result.basic_analysis else 'unknown'}.json",
                mime="application/json"
            )

def generate_smart_recommendations(result):
    """基于分析结果生成智能建议"""
    recommendations = []
    
    # 基于质量评分的建议
    if result.analysis_quality_score < 70:
        recommendations.append("建议补充更多相关信息以提高分析完整性")
    elif result.analysis_quality_score > 90:
        recommendations.append("文档分析质量很高，可以作为重要参考资料")
    
    # 基于文档类型的建议
    if result.document_type == "legal":
        recommendations.append("建议咨询专业法律顾问进行最终确认")
        if result.basic_analysis and hasattr(result.basic_analysis, 'risks') and result.basic_analysis.risks:
            recommendations.append("发现潜在法律风险，建议重点关注并采取相应措施")
    
    elif result.document_type == "academic":
        recommendations.append("建议查阅相关最新研究以获得更全面的视角")
        if len(result.questions) > 3:
            recommendations.append("生成了多个研究问题，可以作为进一步研究的方向")
    
    elif result.document_type == "financial":
        recommendations.append("建议结合市场环境和行业基准进行综合评估")
        if result.basic_analysis and hasattr(result.basic_analysis, 'risk_factors') and result.basic_analysis.risk_factors:
            recommendations.append("识别出财务风险因素，建议制定相应的风险管理策略")
    
    # 基于关键词的建议
    if len(result.keywords) > 10:
        recommendations.append("文档涉及多个关键主题，建议分主题深入分析")
    elif len(result.keywords) < 5:
        recommendations.append("关键词较少，可能需要补充更多相关内容")
    
    return recommendations

def generate_text_report(result):
    """生成文本格式的分析报告"""
    report_lines = [
        "=" * 50,
        "AI智能文档分析报告 / AI Enhanced Document Analysis Report",
        "=" * 50,
        "",
        f"文档类型 / Document Type: {result.document_type}",
        f"分析质量评分 / Analysis Quality Score: {result.analysis_quality_score:.1f}/100",
        "",
        "智能摘要 / AI Summary:",
        "-" * 20,
        result.summary or "摘要生成失败",
        "",
        "关键词 / Keywords:",
        "-" * 20,
        ", ".join(result.keywords) if result.keywords else "无关键词",
        "",
        "关键洞察 / Key Insights:",
        "-" * 20,
    ]
    
    for i, insight in enumerate(result.key_insights, 1):
        report_lines.append(f"{i}. {insight}")
    
    if not result.key_insights:
        report_lines.append("无关键洞察")
    
    report_lines.extend([
        "",
        "思考问题 / Questions:",
        "-" * 20,
    ])
    
    for i, question in enumerate(result.questions, 1):
        report_lines.append(f"Q{i}: {question}")
    
    if not result.questions:
        report_lines.append("无生成问题")
    
    if result.deepseek_analysis:
        report_lines.extend([
            "",
            "DeepSeek 深度分析 / DeepSeek Deep Analysis:",
            "-" * 20,
            result.deepseek_analysis
        ])
    
    report_lines.extend([
        "",
        "=" * 50,
        "报告生成时间 / Report Generated:",
        str(datetime.now()),
        "=" * 50
    ])
    
    return "\n".join(report_lines)

def get_documents_by_type(doc_type):
    """Get documents by type from session state"""
    return {doc_id: doc for doc_id, doc in st.session_state.documents.items() if doc["type"] == doc_type}

if __name__ == "__main__":
    main()