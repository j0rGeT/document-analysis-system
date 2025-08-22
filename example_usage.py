#!/usr/bin/env python3
"""
DeepSeek 文档分析系统使用示例
Example usage of Document Analysis System with DeepSeek
"""

import requests
import json
import time
from pathlib import Path

# API 基础 URL
BASE_URL = "http://localhost:8000"

def upload_document(file_path: str, document_type: str = "general"):
    """上传文档示例"""
    print(f"📤 上传文档: {file_path}")
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {'document_type': document_type}
        
        response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
        
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 上传成功! 文档ID: {result['document_id']}")
        return result['document_id']
    else:
        print(f"❌ 上传失败: {response.text}")
        return None

def enhanced_analysis(document_id: str, analysis_focus: str = "comprehensive"):
    """DeepSeek AI 智能分析示例"""
    print(f"🤖 开始 AI 智能分析...")
    
    response = requests.post(
        f"{BASE_URL}/analyze/enhanced/{document_id}",
        params={"analysis_focus": analysis_focus}
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ AI 分析完成!")
        
        print("\n📝 智能摘要:")
        print(result.get('summary', '无摘要'))
        
        print(f"\n📊 分析质量评分: {result.get('analysis_quality_score', 0):.1f}/100")
        
        print("\n🔑 关键词:")
        for keyword in result.get('keywords', [])[:10]:
            print(f"  • {keyword}")
        
        print("\n💡 关键洞察:")
        for i, insight in enumerate(result.get('key_insights', [])[:5], 1):
            print(f"  {i}. {insight}")
        
        print("\n🤔 思考问题:")
        for i, question in enumerate(result.get('questions', [])[:3], 1):
            print(f"  Q{i}: {question}")
        
        if result.get('deepseek_analysis'):
            print("\n🧠 DeepSeek 深度分析:")
            print(result['deepseek_analysis'][:500] + "..." if len(result['deepseek_analysis']) > 500 else result['deepseek_analysis'])
        
        return result
    else:
        print(f"❌ 分析失败: {response.text}")
        return None

def summarize_document(document_id: str, max_length: int = 200):
    """文档摘要示例"""
    print(f"📝 生成文档摘要 (最大长度: {max_length}字)...")
    
    response = requests.post(
        f"{BASE_URL}/analyze/summarize/{document_id}",
        params={"max_length": max_length}
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ 摘要生成完成!")
        print(f"\n摘要内容:\n{result.get('summary', '无摘要')}")
        return result
    else:
        print(f"❌ 摘要生成失败: {response.text}")
        return None

def extract_keywords(document_id: str):
    """关键词提取示例"""
    print("🔑 提取关键词...")
    
    response = requests.post(
        f"{BASE_URL}/analyze/extract/{document_id}",
        params={"info_type": "keywords"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 提取到 {result.get('count', 0)} 个关键词:")
        for keyword in result.get('extracted_info', []):
            print(f"  • {keyword}")
        return result
    else:
        print(f"❌ 关键词提取失败: {response.text}")
        return None

def search_knowledge_base(query: str, document_type: str = "all"):
    """知识库搜索示例"""
    print(f"🔍 搜索: {query}")
    
    data = {
        "query": query,
        "document_type": document_type,
        "num_results": 5
    }
    
    response = requests.post(f"{BASE_URL}/search", json=data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 找到 {result.get('results_count', 0)} 个相关结果:")
        
        for i, res in enumerate(result.get('results', []), 1):
            print(f"\n  结果 {i} (相似度: {res.get('similarity', 0):.3f}):")
            print(f"    文档: {res.get('metadata', {}).get('filename', '未知')}")
            content = res.get('content', '')
            print(f"    内容预览: {content[:100]}..." if len(content) > 100 else f"    内容: {content}")
        
        return result
    else:
        print(f"❌ 搜索失败: {response.text}")
        return None

def get_system_stats():
    """获取系统统计信息"""
    print("📊 获取系统统计...")
    
    response = requests.get(f"{BASE_URL}/analyze/statistics")
    
    if response.status_code == 200:
        result = response.json()
        stats = result.get('statistics', {})
        
        print("✅ 系统统计信息:")
        print(f"  DeepSeek 状态: {'✅ 已连接' if stats.get('deepseek_available') else '❌ 未连接'}")
        print(f"  支持的文档类型: {', '.join(stats.get('supported_document_types', []))}")
        print(f"  分析功能: {len(stats.get('analysis_features', []))} 项")
        
        return result
    else:
        print(f"❌ 获取统计失败: {response.text}")
        return None

def main():
    """主函数 - 演示完整流程"""
    print("🌟 DeepSeek 文档分析系统使用示例")
    print("=" * 50)
    
    # 1. 检查系统状态
    get_system_stats()
    
    print("\n" + "=" * 50)
    print("📌 注意: 以下示例需要先上传文档")
    print("请将示例文档放在当前目录下，或修改 file_path 变量")
    
    # 示例文档路径 - 请根据实际情况修改
    example_files = [
        ("example_contract.pdf", "legal"),
        ("example_paper.pdf", "academic"),
        ("example_report.pdf", "financial"),
        ("example_document.txt", "general")
    ]
    
    for file_path, doc_type in example_files:
        if Path(file_path).exists():
            print(f"\n" + "=" * 50)
            print(f"🔄 处理文档: {file_path} (类型: {doc_type})")
            
            # 上传文档
            doc_id = upload_document(file_path, doc_type)
            
            if doc_id:
                time.sleep(2)  # 等待处理完成
                
                # AI 智能分析
                analysis_result = enhanced_analysis(doc_id)
                
                time.sleep(1)
                
                # 生成摘要
                summarize_document(doc_id, 150)
                
                time.sleep(1)
                
                # 提取关键词
                extract_keywords(doc_id)
                
                # 搜索相关内容
                if analysis_result and analysis_result.get('keywords'):
                    search_query = analysis_result['keywords'][0] if analysis_result['keywords'] else "文档"
                    search_knowledge_base(search_query, doc_type)
            
            break  # 只处理第一个找到的文件作为示例
    else:
        print("\n⚠️ 未找到示例文档，请先上传文档再运行此示例")
        print("或者通过 Web 界面 (http://localhost:8501) 上传文档后再运行")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 示例程序已停止")
    except Exception as e:
        print(f"\n❌ 程序运行出错: {e}")
        print("请确保:")
        print("1. API 服务器正在运行 (python api.py)")
        print("2. DeepSeek API 密钥已正确配置")
        print("3. 网络连接正常")