#!/usr/bin/env python3
"""
启动脚本 / Startup Script
用于选择启动 Web 界面或 API 服务器
Choose between starting Web interface or API server
"""

import sys
import subprocess
import argparse
from pathlib import Path

def run_web_app():
    """启动 Streamlit Web 应用 / Start Streamlit web application"""
    print("🚀 启动 Web 界面... / Starting web interface...")
    print("📱 访问地址 / Access URL: http://localhost:8501")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])

def run_api_server():
    """启动 FastAPI 服务器 / Start FastAPI server"""
    print("🚀 启动 API 服务器... / Starting API server...")
    print("🔗 API 文档 / API Documentation: http://localhost:8000/docs")
    subprocess.run([sys.executable, "api.py"])

def check_dependencies():
    """检查依赖是否已安装 / Check if dependencies are installed"""
    try:
        import streamlit
        import fastapi
        import chromadb
        import transformers
        print("✅ 所有依赖已安装 / All dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖 / Missing dependency: {e}")
        print("💡 请运行 / Please run: pip install -r requirements.txt")
        return False

def setup_environment():
    """设置环境 / Setup environment"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        print("📝 创建环境配置文件 / Creating environment configuration...")
        env_file.write_text(env_example.read_text())
        print("⚠️  请编辑 .env 文件并添加您的 API 密钥")
        print("⚠️  Please edit .env file and add your API keys")

def main():
    parser = argparse.ArgumentParser(description="文档分析系统启动器 / Document Analysis System Launcher")
    parser.add_argument(
        "--mode", 
        choices=["web", "api", "both"], 
        default="web",
        help="启动模式 / Launch mode: web (Streamlit), api (FastAPI), both (两者 / both)"
    )
    parser.add_argument(
        "--check-deps", 
        action="store_true",
        help="仅检查依赖 / Only check dependencies"
    )
    parser.add_argument(
        "--setup", 
        action="store_true",
        help="设置环境 / Setup environment"
    )
    
    args = parser.parse_args()
    
    print("🌟 欢迎使用文档分析系统 / Welcome to Document Analysis System")
    print("=" * 60)
    
    if args.setup:
        setup_environment()
        return
    
    if args.check_deps:
        check_dependencies()
        return
    
    if not check_dependencies():
        return
    
    setup_environment()
    
    if args.mode == "web":
        run_web_app()
    elif args.mode == "api":
        run_api_server()
    elif args.mode == "both":
        print("🔄 启动两个服务 / Starting both services...")
        print("💡 建议在不同终端窗口中分别启动")
        print("💡 Recommend starting in separate terminal windows")
        print("\n1. Web 界面 / Web interface:")
        print("   python run.py --mode web")
        print("\n2. API 服务器 / API server:")
        print("   python run.py --mode api")

if __name__ == "__main__":
    main()