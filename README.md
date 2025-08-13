# 🤖 AI Recruiter Agent

An intelligent AI-powered recruitment system that uses Google dorking to find LinkedIn profiles and evaluates candidates based on specific criteria using LangChain, with Groq LLM, Cohere embeddings, and Pinecone vector storage.

## 🔒 **Security & API Key Management**

**⚠️ IMPORTANT: Never commit API keys to Git!**

This project uses environment variables for all sensitive configuration. Your API keys are stored locally and never shared in the repository.

### **Quick Setup (Recommended)**

1. **Run the setup script:**
   ```bash
   cd recruiter-ai
   python setup_env.py
   ```

2. **Follow the interactive prompts** to enter your API keys
3. **Your .env file is automatically created** and added to .gitignore

### **Manual Setup**

1. **Copy the example file:**
   ```bash
   cp env_example.txt .env
   ```

2. **Edit .env with your actual API keys:**
   ```bash
   nano .env  # or use your preferred editor
   ```

3. **Set your API keys:**
   ```bash
   GROQ_API_KEY=your_actual_groq_key_here
   COHERE_API_KEY=your_actual_cohere_key_here
   PINECONE_API_KEY=your_actual_pinecone_key_here
   ```

### **Environment Variables Required**

| Variable | Description | Required For |
|----------|-------------|--------------|
| `GROQ_API_KEY` | Your Groq API key | LLM functionality |
| `COHERE_API_KEY` | Your Cohere API key | Embeddings |
| `PINECONE_API_KEY` | Your Pinecone API key | Vector storage |
| `LANGSMITH_API_KEY` | Your LangSmith key | Tracing (optional) |

### **Security Features**

- ✅ **No hardcoded API keys** in source code
- ✅ **Environment variables only** for sensitive data
- ✅ **Comprehensive .gitignore** prevents accidental commits
- ✅ **Setup script** guides secure configuration
- ✅ **Configuration validation** ensures proper setup

## 🚀 Features

- **Google Dorking Search**: Advanced search techniques to find LinkedIn profiles
- **LinkedIn Profile Scraping**: Automated extraction of candidate information
- **AI-Powered Evaluation**: LangChain-based candidate assessment using Groq LLM
- **Vector Similarity Search**: Cohere embeddings with Pinecone vector database
- **Comprehensive Scoring**: Education, experience, skills, and industry-based evaluation
- **Streamlit Web Interface**: User-friendly web application for recruiters
- **Campaign Management**: Full recruitment campaign orchestration
- **Export Capabilities**: JSON and CSV export of results
- **LangSmith Integration**: Advanced tracing and monitoring

## 🏗️ Architecture

The system consists of five main components:

1. **`functions.py`** - Core candidate evaluation functions and data structures
2. **`tools.py`** - Google dorking, LinkedIn scraping, and profile enrichment tools
3. **`vector_store.py`** - Pinecone vector database integration with Cohere embeddings
4. **`query.py`** - LangChain-based evaluation agent with Groq LLM and Streamlit interface
5. **`agent.py`** - Main orchestrator for complete recruitment campaigns
6. **`config.py`** - Configuration management for all providers and settings

## 📋 Prerequisites

- Python 3.8+
- Groq API key (for LLM)
- Cohere API key (for embeddings)
- Pinecone API key (for vector storage)
- LangSmith API key (for tracing, optional)
- Chrome browser (for Selenium)
- ChromeDriver (automatically managed by Selenium)

## 🛠️ Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd recruiter-ai
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables** (choose one method):

   **Method A: Interactive Setup (Recommended)**
   ```bash
   python setup_env.py
   ```

   **Method B: Manual Setup**
   ```bash
   cp env_example.txt .env
   # Edit .env with your API keys
   ```

4. **Verify configuration**:
```bash
python setup_env.py check
```

## 🚀 Usage

### **Command Line Interface**

Run a complete recruitment campaign with Groq:

```bash
python agent.py --mode cli --api-key "your-groq-api-key" --provider groq
```

### **Streamlit Web Interface**

Launch the web application:

```bash
python agent.py --mode streamlit
```

Or directly:

```bash
streamlit run query.py
```

### **Python API**

```python
from agent import AIRecruiterAgent

# Initialize the agent with Groq
agent = AIRecruiterAgent(api_key="your-groq-key", llm_provider="groq")

# Define job requirements
job_reqs = {
    'job_title': 'Senior Software Engineer',
    'required_skills': ['Python', 'Machine Learning', 'AWS'],
    'location': 'San Francisco',
    'min_experience': 5,
    'required_education': 'Computer Science'
}

# Define search strategy
search_strategy = {
    'max_results_per_query': 10
}

# Define evaluation criteria
eval_criteria = {
    'required_schools': ['Stanford University', 'MIT'],
    'required_majors': ['Computer Science'],
    'min_years_experience': 5,
    'required_skills': ['Python', 'Machine Learning']
}

# Run recruitment campaign
result = agent.run_recruitment_campaign(job_reqs, search_strategy, eval_criteria)
print(result)
```

### **Vector Store Operations**

```python
from vector_store import CandidateVectorStore

# Initialize vector store
vector_store = CandidateVectorStore()

# Add candidate profile
candidate_id = vector_store.add_candidate(profile_data)

# Search for similar candidates
results = vector_store.search_candidates("Python developer with ML experience", top_k=5)

# Get database statistics
stats = vector_store.get_statistics()
print(stats)
```

## 🔍 How It Works

### **1. Candidate Discovery**
- **Google Dorking**: Uses advanced search operators to find LinkedIn profiles
- **Query Generation**: Creates multiple search strategies for comprehensive coverage
- **Deduplication**: Removes duplicate candidates based on LinkedIn URLs

### **2. Profile Extraction**
- **LinkedIn Scraping**: Uses Selenium to extract detailed profile information
- **Data Enrichment**: Cleans and standardizes extracted data
- **Vector Embeddings**: Creates Cohere embeddings for semantic search

### **3. AI Evaluation**
- **Groq LLM**: High-performance LLM for candidate assessment
- **Criteria Matching**: Evaluates candidates against job requirements
- **Scoring Algorithm**: Calculates education, experience, and skills scores
- **Recommendation Engine**: Provides actionable hiring recommendations

### **4. Vector Database**
- **Pinecone Integration**: Scalable vector database for candidate storage
- **Semantic Search**: Find similar candidates using embedding similarity
- **Metadata Filtering**: Filter candidates by location, skills, education
- **Real-time Updates**: Add new candidates and update existing profiles

### **5. Campaign Management**
- **Progress Tracking**: Real-time updates on search and evaluation progress
- **Report Generation**: Comprehensive campaign summaries and candidate rankings
- **Export Options**: Multiple format support for integration with other systems

## 📊 Evaluation Criteria

The system evaluates candidates based on:

### **Education (30% weight)**
- **Required Schools**: Top-tier universities (e.g., Stanford, MIT, Harvard)
- **Preferred Schools**: Secondary tier universities
- **Majors**: Field of study alignment
- **Degrees**: Level of education

### **Experience (70% weight)**
- **Years of Experience**: Minimum requirement fulfillment
- **Industry Experience**: Relevant industry background
- **Skills Match**: Required and preferred skill alignment
- **Company Experience**: Target company or similar experience

## 🎯 Search Strategies

### **Multi-Query Approach**
1. **Basic Search**: Job title + skills + location
2. **Education Focus**: School + major requirements
3. **Experience Focus**: Years + industry experience
4. **Company Focus**: Target company + industry

### **Google Dorking Operators**
- `site:linkedin.com/in/` - Restrict to LinkedIn profiles
- `"exact phrase"` - Exact match requirements
- `AND/OR` - Boolean logic for complex queries
- `location:city` - Geographic targeting

### **Vector Similarity Search**
- **Semantic Matching**: Find candidates with similar skills and experience
- **Fuzzy Matching**: Handle variations in job titles and descriptions
- **Context Awareness**: Consider full profile context for better matches

## ⚙️ Configuration Options

### **Environment Variables**
```bash
# LLM Configuration
export LLM_PROVIDER="groq"  # or "openai"
export GROQ_MODEL="llama3-70b-8192"
export LLM_TEMPERATURE="0.1"

# Embedding Configuration
export EMBEDDING_PROVIDER="cohere"
export COHERE_MODEL="embed-english-v3.0"

# Vector Store Configuration
export VECTOR_STORE_PROVIDER="pinecone"
export PINECONE_ENVIRONMENT="gcp-starter"
export PINECONE_INDEX_NAME="recruiter-candidates"

# LangSmith Configuration
export LANGSMITH_TRACING="true"
export LANGSMITH_PROJECT="ai-recruiter-agent"
```

### **Scoring Thresholds**
- **Strongly Recommend**: ≥80/100
- **Recommend**: ≥60/100
- **Consider**: ≥40/100
- **Do Not Recommend**: <40/100

### **Search Parameters**
- **Max Results per Query**: Configurable (default: 10)
- **Search Delays**: Rate limiting (default: 2-4 seconds)
- **Multiple Queries**: Education, experience, industry focus
- **Vector Search**: Top-K results with similarity scores

## 🔒 Security & Compliance

### **Data Privacy**
- No persistent storage of candidate data
- Configurable data retention policies
- Secure API key management
- Vector database encryption

### **Rate Limiting**
- Respectful scraping delays
- Configurable request limits
- Anti-detection measures
- API rate limit compliance

### **Terms of Service**
- LinkedIn compliance considerations
- Google search policy adherence
- Ethical scraping practices
- Provider terms compliance

## 📈 Performance & Scalability

### **Optimization Features**
- **Parallel Processing**: Concurrent profile scraping
- **Batch Operations**: Efficient data processing
- **Vector Caching**: Avoid re-computing embeddings
- **Resource Management**: Memory and browser instance optimization

### **Scalability Considerations**
- **Horizontal Scaling**: Multiple agent instances
- **Queue Management**: Background job processing
- **Database Integration**: Pinecone for high-scale vector operations
- **API Endpoints**: RESTful service architecture

## 🔮 Future Enhancements

### **Planned Features**
- **Resume Parsing**: AI-powered resume analysis
- **Candidate Matching**: Enhanced semantic similarity scoring
- **Interview Scheduling**: Automated coordination
- **ATS Integration**: Applicant tracking system connectivity

### **Extensibility Points**
- **Plugin Architecture**: Custom evaluation modules
- **Multi-Platform**: Extend beyond LinkedIn
- **Custom Evaluators**: Domain-specific criteria
- **API Ecosystem**: Third-party integrations

## 🚨 Important Considerations

### **Legal & Ethical**
- **LinkedIn Terms**: Ensure compliance with usage policies
- **Data Privacy**: Handle candidate information responsibly
- **Rate Limiting**: Implement appropriate delays
- **Consent**: Consider legal implications

### **Technical Limitations**
- **LinkedIn Changes**: HTML structure updates may require selector updates
- **CAPTCHA/Blocking**: Anti-bot measures may require adaptation
- **Profile Access**: Some profiles may be private or restricted
- **API Limits**: Respect provider rate limits and quotas

### **Resource Requirements**
- **Chrome Browser**: Required for Selenium
- **ChromeDriver**: Automatically managed
- **Memory**: Monitor during large campaigns
- **Network**: Stable internet connection required

## 🎉 Getting Started

1. **Install Dependencies**: `pip install -r requirements.txt`
2. **Set up Environment**: `python setup_env.py`
3. **Verify Configuration**: `python setup_env.py check`
4. **Run Demo**: `python demo_simple.py`
5. **Test System**: `python test_system_simple.py`
6. **Launch Web App**: `streamlit run query.py`

## 📞 Support & Contributing

- **Documentation**: Comprehensive README and examples
- **Testing**: Automated test suite
- **Configuration**: Environment-specific settings
- **Extensibility**: Modular architecture for customizations

## ⚡ Quick Start Example

```python
# Minimal example to get started
from agent import AIRecruiterAgent

agent = AIRecruiterAgent(api_key="your-groq-key", llm_provider="groq")

# Simple search
result = agent.run_recruitment_campaign(
    job_requirements={
        'job_title': 'Data Scientist',
        'required_skills': ['Python', 'SQL'],
        'location': 'New York'
    },
    search_strategy={'max_results_per_query': 5},
    evaluation_criteria={'min_years_experience': 2}
)

print(f"Found {result['candidates_found']} candidates")

# Vector search
similar_candidates = agent.search_vector_database("Python developer with ML experience", top_k=3)
print(f"Found {len(similar_candidates)} similar candidates")
```

---

**Happy Recruiting! 🎉**
