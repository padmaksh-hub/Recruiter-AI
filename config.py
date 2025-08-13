"""
Configuration file for the AI Recruiter Agent

This file contains default settings and configuration options.
All API keys must be set via environment variables.
"""

import os
from typing import Dict, List, Optional


class Config:
    """Configuration class for the AI Recruiter Agent"""
    
    # API Keys - All must be set via environment variables
    OPENAI_API_KEY: Optional[str] = os.getenv('OPENAI_API_KEY')
    GROQ_API_KEY: Optional[str] = os.getenv('GROQ_API_KEY')
    COHERE_API_KEY: Optional[str] = os.getenv('COHERE_API_KEY')
    PINECONE_API_KEY: Optional[str] = os.getenv('PINECONE_API_KEY')
    LANGSMITH_API_KEY: Optional[str] = os.getenv('LANGSMITH_API_KEY')
    
    # LLM Configuration
    LLM_PROVIDER: str = os.getenv('LLM_PROVIDER', 'groq')  # 'groq', 'openai', 'anthropic'
    GROQ_MODEL: str = os.getenv('GROQ_MODEL', 'llama3-70b-8192')
    OPENAI_MODEL: str = os.getenv('OPENAI_MODEL', 'gpt-4')
    LLM_TEMPERATURE: float = float(os.getenv('LLM_TEMPERATURE', '0.1'))
    
    # Embedding Configuration
    EMBEDDING_PROVIDER: str = os.getenv('EMBEDDING_PROVIDER', 'cohere')  # 'cohere', 'openai', 'sentence-transformers'
    COHERE_MODEL: str = os.getenv('COHERE_MODEL', 'embed-english-v3.0')
    OPENAI_EMBEDDING_MODEL: str = os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-3-small')
    
    # Vector Store Configuration
    VECTOR_STORE_PROVIDER: str = os.getenv('VECTOR_STORE_PROVIDER', 'pinecone')  # 'pinecone', 'faiss', 'chroma'
    PINECONE_ENVIRONMENT: str = os.getenv('PINECONE_ENVIRONMENT', 'gcp-starter')
    PINECONE_INDEX_NAME: str = os.getenv('PINECONE_INDEX_NAME', 'recruiter-candidates')
    VECTOR_DIMENSION: int = int(os.getenv('VECTOR_DIMENSION', '1024'))
    TOP_K_RESULTS: int = int(os.getenv('TOP_K_RESULTS', '10'))
    
    # LangSmith Configuration
    LANGSMITH_PROJECT: str = os.getenv('LANGSMITH_PROJECT', 'ai-recruiter-agent')
    LANGSMITH_TRACING: bool = os.getenv('LANGSMITH_TRACING', 'true').lower() == 'true'
    
    # Search Configuration
    MAX_RESULTS_PER_QUERY: int = int(os.getenv('MAX_RESULTS_PER_QUERY', '10'))
    MAX_CANDIDATES_PER_CAMPAIGN: int = int(os.getenv('MAX_CANDIDATES_PER_CAMPAIGN', '50'))
    SEARCH_DELAY_SECONDS: float = float(os.getenv('SEARCH_DELAY_SECONDS', '2.0'))
    
    # Scraping Configuration
    SELENIUM_HEADLESS: bool = os.getenv('SELENIUM_HEADLESS', 'true').lower() == 'true'
    SELENIUM_TIMEOUT: int = int(os.getenv('SELENIUM_TIMEOUT', '30'))
    SCRAPING_DELAY_MIN: float = float(os.getenv('SCRAPING_DELAY_MIN', '2.0'))
    SCRAPING_DELAY_MAX: float = float(os.getenv('SCRAPING_DELAY_MAX', '4.0'))
    
    # Evaluation Configuration
    EDUCATION_WEIGHT: float = float(os.getenv('EDUCATION_WEIGHT', '0.3'))
    EXPERIENCE_WEIGHT: float = float(os.getenv('EXPERIENCE_WEIGHT', '0.7'))
    
    # Scoring Thresholds
    SCORE_STRONGLY_RECOMMEND: int = int(os.getenv('SCORE_STRONGLY_RECOMMEND', '80'))
    SCORE_RECOMMEND: int = int(os.getenv('SCORE_RECOMMEND', '60'))
    SCORE_CONSIDER: int = int(os.getenv('SCORE_CONSIDER', '40'))
    
    # Default Evaluation Criteria
    DEFAULT_REQUIRED_SCHOOLS: List[str] = [
        "Stanford University",
        "MIT",
        "Harvard University",
        "UC Berkeley",
        "Carnegie Mellon University"
    ]
    
    DEFAULT_PREFERRED_SCHOOLS: List[str] = [
        "UCLA",
        "UC San Diego",
        "University of Washington",
        "Georgia Tech",
        "University of Illinois Urbana-Champaign"
    ]
    
    DEFAULT_REQUIRED_MAJORS: List[str] = [
        "Computer Science",
        "Software Engineering",
        "Computer Engineering"
    ]
    
    DEFAULT_PREFERRED_MAJORS: List[str] = [
        "Data Science",
        "AI/ML",
        "Information Technology",
        "Mathematics",
        "Physics"
    ]
    
    DEFAULT_REQUIRED_SKILLS: List[str] = [
        "Python",
        "JavaScript",
        "SQL"
    ]
    
    DEFAULT_PREFERRED_SKILLS: List[str] = [
        "Machine Learning",
        "Deep Learning",
        "AWS",
        "Docker",
        "Kubernetes"
    ]
    
    DEFAULT_REQUIRED_INDUSTRIES: List[str] = [
        "Technology",
        "Software",
        "Information Technology"
    ]
    
    DEFAULT_PREFERRED_INDUSTRIES: List[str] = [
        "AI/ML",
        "Data",
        "Cloud Computing",
        "Cybersecurity"
    ]
    
    # Location Preferences
    DEFAULT_LOCATIONS: List[str] = [
        "San Francisco",
        "New York",
        "Seattle",
        "Austin",
        "Remote"
    ]
    
    # User Agent Strings
    USER_AGENTS: List[str] = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    ]
    
    # Rate Limiting
    REQUESTS_PER_MINUTE: int = int(os.getenv('REQUESTS_PER_MINUTE', '30'))
    REQUESTS_PER_HOUR: int = int(os.getenv('REQUESTS_PER_HOUR', '1000'))
    
    # File Paths
    OUTPUT_DIR: str = os.getenv('OUTPUT_DIR', 'recruitment_results')
    LOG_DIR: str = os.getenv('LOG_DIR', 'logs')
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    @classmethod
    def get_default_criteria(cls) -> Dict:
        """Get default evaluation criteria"""
        return {
            'required_schools': cls.DEFAULT_REQUIRED_SCHOOLS,
            'preferred_schools': cls.DEFAULT_PREFERRED_SCHOOLS,
            'required_majors': cls.DEFAULT_REQUIRED_MAJORS,
            'preferred_majors': cls.DEFAULT_PREFERRED_MAJORS,
            'min_years_experience': 2,
            'required_skills': cls.DEFAULT_REQUIRED_SKILLS,
            'preferred_skills': cls.DEFAULT_PREFERRED_SKILLS,
            'required_industries': cls.DEFAULT_REQUIRED_INDUSTRIES,
            'preferred_industries': cls.DEFAULT_PREFERRED_INDUSTRIES,
            'location_preferences': cls.DEFAULT_LOCATIONS,
            'seniority_level': 'mid'
        }
    
    @classmethod
    def get_search_strategy(cls) -> Dict:
        """Get default search strategy"""
        return {
            'max_results_per_query': cls.MAX_RESULTS_PER_QUERY,
            'max_candidates_per_campaign': cls.MAX_CANDIDATES_PER_CAMPAIGN,
            'search_delay': cls.SEARCH_DELAY_SECONDS,
            'use_multiple_queries': True,
            'include_education_search': True,
            'include_experience_search': True,
            'include_industry_search': True
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate the configuration"""
        errors = []
        
        # Check for required API keys based on selected providers
        if cls.LLM_PROVIDER == 'groq' and not cls.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is required when using Groq as LLM provider")
        elif cls.LLM_PROVIDER == 'openai' and not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is required when using OpenAI as LLM provider")
        
        if cls.EMBEDDING_PROVIDER == 'cohere' and not cls.COHERE_API_KEY:
            errors.append("COHERE_API_KEY is required when using Cohere as embedding provider")
        elif cls.EMBEDDING_PROVIDER == 'openai' and not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is required when using OpenAI as embedding provider")
        
        if cls.VECTOR_STORE_PROVIDER == 'pinecone' and not cls.PINECONE_API_KEY:
            errors.append("PINECONE_API_KEY is required when using Pinecone as vector store")
        
        if cls.EDUCATION_WEIGHT + cls.EXPERIENCE_WEIGHT != 1.0:
            errors.append("Education and experience weights must sum to 1.0")
        
        if cls.SCORE_STRONGLY_RECOMMEND < cls.SCORE_RECOMMEND < cls.SCORE_CONSIDER:
            errors.append("Score thresholds must be in descending order")
        
        if errors:
            print("Configuration validation failed:")
            for error in errors:
                print(f"  - {error}")
            return False
        
        return True
    
    @classmethod
    def print_config(cls):
        """Print the current configuration"""
        print("🔧 AI Recruiter Agent Configuration")
        print("=" * 50)
        
        print(f"LLM Provider: {cls.LLM_PROVIDER}")
        if cls.LLM_PROVIDER == 'groq':
            print(f"Groq Model: {cls.GROQ_MODEL}")
            print(f"Groq API Key: {'✅ Set' if cls.GROQ_API_KEY else '❌ Not Set'}")
        elif cls.LLM_PROVIDER == 'openai':
            print(f"OpenAI Model: {cls.OPENAI_MODEL}")
            print(f"OpenAI API Key: {'✅ Set' if cls.OPENAI_API_KEY else '❌ Not Set'}")
        
        print(f"Embedding Provider: {cls.EMBEDDING_PROVIDER}")
        if cls.EMBEDDING_PROVIDER == 'cohere':
            print(f"Cohere Model: {cls.COHERE_MODEL}")
            print(f"Cohere API Key: {'✅ Set' if cls.COHERE_API_KEY else '❌ Not Set'}")
        elif cls.EMBEDDING_PROVIDER == 'openai':
            print(f"OpenAI Embedding Model: {cls.OPENAI_EMBEDDING_MODEL}")
            print(f"OpenAI API Key: {'✅ Set' if cls.OPENAI_API_KEY else '❌ Not Set'}")
        
        print(f"Vector Store: {cls.VECTOR_STORE_PROVIDER}")
        if cls.VECTOR_STORE_PROVIDER == 'pinecone':
            print(f"Pinecone Index: {cls.PINECONE_INDEX_NAME}")
            print(f"Pinecone Environment: {cls.PINECONE_ENVIRONMENT}")
            print(f"Pinecone API Key: {'✅ Set' if cls.PINECONE_API_KEY else '❌ Not Set'}")
        
        print(f"LangSmith Tracing: {cls.LANGSMITH_TRACING}")
        if cls.LANGSMITH_TRACING:
            print(f"LangSmith API Key: {'✅ Set' if cls.LANGSMITH_API_KEY else '❌ Not Set'}")
        
        print(f"LLM Temperature: {cls.LLM_TEMPERATURE}")
        print(f"Max Results per Query: {cls.MAX_RESULTS_PER_QUERY}")
        print(f"Max Candidates per Campaign: {cls.MAX_CANDIDATES_PER_CAMPAIGN}")
        print(f"Education Weight: {cls.EDUCATION_WEIGHT}")
        print(f"Experience Weight: {cls.EXPERIENCE_WEIGHT}")
        print(f"Strongly Recommend Threshold: {cls.SCORE_STRONGLY_RECOMMEND}")
        print(f"Recommend Threshold: {cls.SCORE_RECOMMEND}")
        print(f"Consider Threshold: {cls.SCORE_CONSIDER}")
        print(f"Selenium Headless: {cls.SELENIUM_HEADLESS}")
        print(f"Search Delay: {cls.SEARCH_DELAY_SECONDS}s")
        print(f"Scraping Delay: {cls.SCRAPING_DELAY_MIN}-{cls.SCRAPING_DELAY_MAX}s")
        print(f"Output Directory: {cls.OUTPUT_DIR}")
        print(f"Log Level: {cls.LOG_LEVEL}")


# Environment-specific configurations
class DevelopmentConfig(Config):
    """Development environment configuration"""
    LOG_LEVEL = 'DEBUG'
    SELENIUM_HEADLESS = False
    SEARCH_DELAY_SECONDS = 1.0
    SCRAPING_DELAY_MIN = 1.0
    SCRAPING_DELAY_MAX = 2.0
    LANGSMITH_TRACING = True


class ProductionConfig(Config):
    """Production environment configuration"""
    LOG_LEVEL = 'WARNING'
    SELENIUM_HEADLESS = True
    SEARCH_DELAY_SECONDS = 3.0
    SCRAPING_DELAY_MIN = 3.0
    SCRAPING_DELAY_MAX = 5.0
    LANGSMITH_TRACING = True


class TestingConfig(Config):
    """Testing environment configuration"""
    LOG_LEVEL = 'DEBUG'
    SELENIUM_HEADLESS = True
    MAX_RESULTS_PER_QUERY = 2
    MAX_CANDIDATES_PER_CAMPAIGN = 5
    LANGSMITH_TRACING = False


# Configuration factory
def get_config(environment: str = "") -> Config:
    """Get configuration for the specified environment"""
    if environment is None:
        environment = os.getenv('ENVIRONMENT', 'development').lower()
    
    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    
    config_class = configs.get(environment, DevelopmentConfig)
    return config_class()


# Default configuration instance
config = get_config()

if __name__ == "__main__":
    # Print configuration when run directly
    config.print_config()
    
    # Validate configuration
    if config.validate_config():
        print("\n✅ Configuration is valid")
    else:
        print("\n❌ Configuration has errors")
        print("\n💡 To fix configuration errors:")
        print("1. Set required API keys as environment variables")
        print("2. Check the .env.example file for required variables")
        print("3. Run 'source .env' to load your environment variables")
