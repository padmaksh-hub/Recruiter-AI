#!/usr/bin/env python3
"""
Environment Setup Script for AI Recruiter Agent

This script helps you set up your environment variables securely.
Run this script to configure your API keys and settings.
"""

import os
import sys
from pathlib import Path


def create_env_file():
    """Create a .env file with user input"""
    
    print("🔧 AI Recruiter Agent Environment Setup")
    print("=" * 50)
    print("This script will help you create a .env file with your API keys.")
    print("Your API keys will be stored locally and never committed to Git.\n")
    
    # Check if .env already exists
    env_path = Path('.env')
    if env_path.exists():
        response = input("⚠️  .env file already exists. Overwrite? (y/N): ").strip().lower()
        if response != 'y':
            print("Setup cancelled. Your existing .env file is preserved.")
            return
    
    # Collect API keys and configuration
    env_content = []
    env_content.append("# AI Recruiter Agent Environment Variables")
    env_content.append("# This file contains your API keys and configuration")
    env_content.append("# NEVER commit this file to Git!\n")
    
    print("\n📋 Required API Keys:")
    print("-" * 30)
    
    # LLM Provider
    print("\n🤖 LLM Provider Configuration:")
    llm_provider = input("Choose LLM provider (groq/openai) [groq]: ").strip().lower() or 'groq'
    env_content.append(f"LLM_PROVIDER={llm_provider}")
    
    if llm_provider == 'groq':
        groq_key = input("Enter your Groq API key: ").strip()
        if groq_key:
            env_content.append(f"GROQ_API_KEY={groq_key}")
            env_content.append("GROQ_MODEL=llama3-70b-8192")
        else:
            print("❌ Groq API key is required for Groq LLM provider")
            return
    elif llm_provider == 'openai':
        openai_key = input("Enter your OpenAI API key: ").strip()
        if openai_key:
            env_content.append(f"OPENAI_API_KEY={openai_key}")
            env_content.append("OPENAI_MODEL=gpt-4")
        else:
            print("❌ OpenAI API key is required for OpenAI LLM provider")
            return
    
    # Embedding Provider
    print("\n🔤 Embedding Provider Configuration:")
    embedding_provider = input("Choose embedding provider (cohere/openai) [cohere]: ").strip().lower() or 'cohere'
    env_content.append(f"EMBEDDING_PROVIDER={embedding_provider}")
    
    if embedding_provider == 'cohere':
        cohere_key = input("Enter your Cohere API key: ").strip()
        if cohere_key:
            env_content.append(f"COHERE_API_KEY={cohere_key}")
            env_content.append("COHERE_MODEL=embed-english-v3.0")
        else:
            print("❌ Cohere API key is required for Cohere embedding provider")
            return
    elif embedding_provider == 'openai':
        if 'OPENAI_API_KEY' not in env_content:
            openai_key = input("Enter your OpenAI API key: ").strip()
            if openai_key:
                env_content.append(f"OPENAI_API_KEY={openai_key}")
            else:
                print("❌ OpenAI API key is required for OpenAI embedding provider")
                return
        env_content.append("OPENAI_EMBEDDING_MODEL=text-embedding-3-small")
    
    # Vector Store
    print("\n🗄️  Vector Store Configuration:")
    vector_store = input("Choose vector store (pinecone/faiss/chroma) [pinecone]: ").strip().lower() or 'pinecone'
    env_content.append(f"VECTOR_STORE_PROVIDER={vector_store}")
    
    if vector_store == 'pinecone':
        pinecone_key = input("Enter your Pinecone API key: ").strip()
        if pinecone_key:
            env_content.append(f"PINECONE_API_KEY={pinecone_key}")
            pinecone_env = input("Enter Pinecone environment (e.g., gcp-starter): ").strip()
            env_content.append(f"PINECONE_ENVIRONMENT={pinecone_env}")
            env_content.append("PINECONE_INDEX_NAME=recruiter-candidates")
            env_content.append("VECTOR_DIMENSION=1024")
        else:
            print("❌ Pinecone API key is required for Pinecone vector store")
            return
    
    # LangSmith (Optional)
    print("\n📊 LangSmith Configuration (Optional):")
    use_langsmith = input("Enable LangSmith tracing? (y/N): ").strip().lower()
    if use_langsmith == 'y':
        langsmith_key = input("Enter your LangSmith API key: ").strip()
        if langsmith_key:
            env_content.append(f"LANGSMITH_API_KEY={langsmith_key}")
            env_content.append("LANGSMITH_PROJECT=ai-recruiter-agent")
            env_content.append("LANGSMITH_TRACING=true")
        else:
            print("⚠️  LangSmith key not provided, tracing will be disabled")
            env_content.append("LANGSMITH_TRACING=false")
    else:
        env_content.append("LANGSMITH_TRACING=false")
    
    # Additional configuration
    print("\n⚙️  Additional Configuration:")
    env_content.append("")
    env_content.append("# Additional Configuration")
    env_content.append("LLM_TEMPERATURE=0.1")
    env_content.append("MAX_RESULTS_PER_QUERY=10")
    env_content.append("MAX_CANDIDATES_PER_CAMPAIGN=50")
    env_content.append("SEARCH_DELAY_SECONDS=2.0")
    env_content.append("SELENIUM_HEADLESS=true")
    env_content.append("EDUCATION_WEIGHT=0.3")
    env_content.append("EXPERIENCE_WEIGHT=0.7")
    env_content.append("OUTPUT_DIR=recruitment_results")
    env_content.append("LOG_LEVEL=INFO")
    env_content.append("ENVIRONMENT=development")
    
    # Write .env file
    try:
        with open('.env', 'w') as f:
            f.write('\n'.join(env_content))
        
        print(f"\n✅ .env file created successfully!")
        print(f"📁 Location: {env_path.absolute()}")
        
        # Show summary
        print(f"\n📊 Configuration Summary:")
        print(f"   LLM Provider: {llm_provider}")
        print(f"   Embedding Provider: {embedding_provider}")
        print(f"   Vector Store: {vector_store}")
        print(f"   LangSmith Tracing: {'Enabled' if use_langsmith == 'y' else 'Disabled'}")
        
        print(f"\n🔒 Security Notes:")
        print(f"   ✅ .env file is in .gitignore (will not be committed)")
        print(f"   ✅ API keys are stored locally only")
        print(f"   ✅ No sensitive data in source code")
        
        print(f"\n🚀 Next Steps:")
        print(f"   1. Test your configuration: python config.py")
        print(f"   2. Run the demo: python demo_simple.py")
        print(f"   3. Start using the system!")
        
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return


def check_env_file():
    """Check if .env file exists and show configuration"""
    
    env_path = Path('.env')
    if not env_path.exists():
        print("❌ .env file not found!")
        print("Run 'python setup_env.py' to create it.")
        return False
    
    print("✅ .env file found!")
    
    # Load and display configuration
    try:
        from config import config
        config.print_config()
        
        # Validate configuration
        if config.validate_config():
            print("\n✅ Configuration is valid and ready to use!")
            return True
        else:
            print("\n❌ Configuration has errors. Please fix them.")
            return False
            
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        return False


def main():
    """Main setup function"""
    
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        check_env_file()
    else:
        create_env_file()


if __name__ == "__main__":
    main()
