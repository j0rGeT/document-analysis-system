#!/usr/bin/env python3
"""
DeepSeek 集成测试脚本
Test script for DeepSeek integration
"""

import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent))

from src.config import get_settings
from src.deepseek_client import DeepSeekClient
from src.enhanced_analyzer import EnhancedDocumentAnalyzer

def test_deepseek_connection():
    """测试 DeepSeek API 连接"""
    print("🔍 测试 DeepSeek API 连接...")
    
    settings = get_settings()
    
    if not settings.deepseek_api_key:
        print("❌ 未配置 DeepSeek API 密钥")
        print("请在 .env 文件中设置 DEEPSEEK_API_KEY")
        return False
    
    try:
        client = DeepSeekClient(settings.deepseek_api_key)
        
        # 测试连接
        if client.check_api_status():
            print("✅ DeepSeek API 连接成功!")
            return True
        else:
            print("❌ DeepSeek API 连接失败")
            return False
    
    except Exception as e:
        print(f"❌ DeepSeek API 测试出错: {e}")
        return False

def test_deepseek_analysis():
    """测试 DeepSeek 分析功能"""
    print("\n🧪 测试 DeepSeek 分析功能...")
    
    settings = get_settings()
    
    if not settings.deepseek_api_key:
        print("❌ 跳过测试 - 未配置 DeepSeek API 密钥")
        return False
    
    try:
        client = DeepSeekClient(settings.deepseek_api_key)
        
        # 测试文本
        test_text = """
        本合同是甲乙双方就软件开发项目达成的协议。
        甲方委托乙方开发一个文档分析系统，包含以下功能：
        1. 文档上传和处理
        2. AI智能分析
        3. 知识库管理
        4. 数据可视化
        
        项目总金额为50万元人民币，分三期付款。
        开发周期为6个月，要求系统支持多种文档格式。
        """
        
        print("📝 测试文本摘要...")
        summary = client.summarize_text(test_text, 100)
        print(f"摘要: {summary}")
        
        print("\n🔑 测试关键词提取...")
        keywords = client.extract_key_information(test_text, "keywords")
        print(f"关键词: {', '.join(keywords[:5])}")
        
        print("\n❓ 测试问题生成...")
        questions = client.generate_questions(test_text, 3)
        for i, q in enumerate(questions, 1):
            print(f"Q{i}: {q}")
        
        print("\n🧠 测试文档分析...")
        analysis = client.analyze_document_content(test_text, "legal", "comprehensive")
        print(f"分析结果: {analysis[:200]}...")
        
        print("\n✅ DeepSeek 分析功能测试完成!")
        return True
    
    except Exception as e:
        print(f"❌ DeepSeek 分析测试出错: {e}")
        return False

def test_enhanced_analyzer():
    """测试增强分析器"""
    print("\n🔧 测试增强分析器...")
    
    try:
        analyzer = EnhancedDocumentAnalyzer()
        stats = analyzer.get_analysis_statistics()
        
        print("📊 分析器统计信息:")
        print(f"  DeepSeek 可用: {stats['deepseek_available']}")
        print(f"  DeepSeek 状态: {stats['deepseek_status']}")
        print(f"  支持文档类型: {', '.join(stats['supported_document_types'])}")
        print(f"  分析功能数量: {len(stats['analysis_features'])}")
        
        if stats['deepseek_available']:
            print("\n🧪 测试增强分析...")
            
            test_text = """
            这是一份学术研究报告，探讨了人工智能在文档分析领域的应用。
            研究方法包括文献综述、实验设计和数据分析。
            主要发现是AI模型能够有效提高文档处理的准确性和效率。
            """
            
            result = analyzer.analyze_document(test_text, "test_doc", "academic")
            
            print(f"  分析质量评分: {result.analysis_quality_score:.1f}/100")
            print(f"  生成关键词数量: {len(result.keywords)}")
            print(f"  关键洞察数量: {len(result.key_insights)}")
            print(f"  生成问题数量: {len(result.questions)}")
            
            if result.summary:
                print(f"  AI摘要: {result.summary[:100]}...")
        
        print("\n✅ 增强分析器测试完成!")
        return True
    
    except Exception as e:
        print(f"❌ 增强分析器测试出错: {e}")
        return False

def test_configuration():
    """测试配置"""
    print("\n⚙️ 测试配置...")
    
    settings = get_settings()
    
    print("📋 当前配置:")
    print(f"  DeepSeek API Key: {'已配置' if settings.deepseek_api_key else '未配置'}")
    print(f"  DeepSeek Base URL: {settings.deepseek_base_url}")
    print(f"  DeepSeek Model: {settings.deepseek_model}")
    print(f"  使用 DeepSeek: {settings.use_deepseek}")
    print(f"  最大 Token 数: {settings.deepseek_max_tokens}")
    print(f"  温度参数: {settings.deepseek_temperature}")
    
    # 检查必要目录
    print(f"\n📁 数据目录:")
    print(f"  上传目录: {settings.upload_dir} ({'存在' if Path(settings.upload_dir).exists() else '不存在'})")
    print(f"  处理目录: {settings.processed_dir} ({'存在' if Path(settings.processed_dir).exists() else '不存在'})")
    print(f"  数据库目录: {settings.chroma_db_path} ({'存在' if Path(settings.chroma_db_path).exists() else '不存在'})")
    
    return True

def main():
    """主测试函数"""
    print("🧪 DeepSeek 集成测试")
    print("=" * 50)
    
    test_results = []
    
    # 测试配置
    print("1️⃣ 配置测试")
    test_results.append(test_configuration())
    
    # 测试 DeepSeek 连接
    print("\n2️⃣ DeepSeek 连接测试")
    connection_ok = test_deepseek_connection()
    test_results.append(connection_ok)
    
    # 如果连接正常，继续其他测试
    if connection_ok:
        print("\n3️⃣ DeepSeek 分析功能测试")
        test_results.append(test_deepseek_analysis())
        
        print("\n4️⃣ 增强分析器测试")
        test_results.append(test_enhanced_analyzer())
    else:
        print("\n⚠️ 跳过功能测试 - DeepSeek 连接失败")
        print("请检查:")
        print("  1. DeepSeek API 密钥是否正确")
        print("  2. 网络连接是否正常")
        print("  3. DeepSeek 服务是否可用")
    
    # 测试结果汇总
    print("\n" + "=" * 50)
    print("📊 测试结果汇总:")
    
    passed = sum(test_results)
    total = len(test_results)
    
    print(f"✅ 通过: {passed}/{total}")
    
    if passed == total:
        print("🎉 所有测试通过! DeepSeek 集成正常工作")
    elif passed > 0:
        print("⚠️ 部分测试通过，请检查失败的项目")
    else:
        print("❌ 所有测试失败，请检查配置和网络连接")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n👋 测试已停止")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 测试程序出错: {e}")
        sys.exit(1)