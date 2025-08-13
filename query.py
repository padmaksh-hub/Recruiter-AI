import os
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import pandas as pd

# LangChain imports with fallbacks
try:
    from langchain_groq import ChatGroq
except ImportError:
    try:
        from langchain_community.chat_models import ChatGroq
    except ImportError:
        # Fallback: create a mock ChatGroq class
        class ChatGroq:
            def __init__(self, **kwargs):
                self.temperature = kwargs.get('temperature', 0.1)
                self.model_name = kwargs.get('model_name', 'llama3-70b-8192')
            
            def predict(self, text):
                return f"Mock Groq response to: {text[:50]}..."
            
            def __call__(self, messages):
                return f"Mock Groq response to: {len(messages)} messages"

try:
    from langchain_community.chat_models import ChatOpenAI
except ImportError:
    from langchain.chat_models import ChatOpenAI

from langchain.schema import HumanMessage, SystemMessage, AIMessage
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.chains import LLMChain
from langchain.agents import Tool, AgentExecutor, LLMSingleActionAgent
from langchain.schema import AgentAction, AgentFinish
from langchain.memory import ConversationBufferMemory
from langchain.callbacks import StreamlitCallbackHandler
import streamlit as st

# Import our custom modules
from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
from tools import GoogleDorker, LinkedInScraper, ProfileEnricher
from vector_store import CandidateVectorStore
from config import config


class CandidateEvaluationAgent:
    """AI agent for evaluating candidates using LangChain with Groq LLM"""
    
    def __init__(self, api_key: str = None, llm_provider: str = None):
        self.config = config
        self.llm_provider = llm_provider or self.config.LLM_PROVIDER
        self.api_key = api_key or self._get_api_key()
        
        # Initialize LLM based on provider
        self.llm = self._setup_llm()
        
        # Initialize vector store
        self.vector_store = CandidateVectorStore()
        
        self.memory = ConversationBufferMemory(memory_key="chat_history")
        self.setup_agent()
    
    def _get_api_key(self) -> str:
        """Get the appropriate API key based on LLM provider"""
        if self.llm_provider == 'groq':
            return self.config.GROQ_API_KEY
        elif self.llm_provider == 'openai':
            return self.config.OPENAI_API_KEY
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")
    
    def _setup_llm(self):
        """Set up the LLM based on the selected provider"""
        try:
            if self.llm_provider == 'groq':
                llm = ChatGroq(
                    temperature=self.config.LLM_TEMPERATURE,
                    groq_api_key=self.config.GROQ_API_KEY,
                    model_name=self.config.GROQ_MODEL
                )
                st.info(f"✅ Using Groq LLM: {self.config.GROQ_MODEL}")
            elif self.llm_provider == 'openai':
                llm = ChatOpenAI(
                    temperature=self.config.LLM_TEMPERATURE,
                    openai_api_key=self.config.OPENAI_API_KEY,
                    model_name=self.config.OPENAI_MODEL
                )
                st.info(f"✅ Using OpenAI LLM: {self.config.OPENAI_MODEL}")
            else:
                raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")
            
            return llm
            
        except Exception as e:
            st.error(f"❌ Failed to initialize LLM: {e}")
            raise
    
    def setup_agent(self):
        """Set up the LangChain agent with tools and prompts"""
        
        # Define tools
        self.tools = [
            Tool(
                name="evaluate_candidate",
                func=self._evaluate_candidate,
                description="Evaluate a candidate profile against specific criteria and return a detailed assessment"
            ),
            Tool(
                name="search_candidates",
                func=self._search_candidates,
                description="Search for candidates using Google dorking and return LinkedIn profile URLs"
            ),
            Tool(
                name="scrape_profile",
                func=self._scrape_profile,
                description="Scrape a LinkedIn profile URL and return structured profile data"
            ),
            Tool(
                name="generate_search_query",
                func=self._generate_search_query,
                description="Generate an optimized Google dorking query based on job requirements"
            ),
            Tool(
                name="vector_search",
                func=self._vector_search,
                description="Search for candidates using vector similarity in the candidate database"
            ),
            Tool(
                name="add_to_database",
                func=self._add_to_database,
                description="Add a candidate profile to the vector database for future searches"
            )
        ]
        
        # Define the prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_system_prompt()),
            ("human", "{input}"),
            ("human", "Given the above conversation history, what would you like to do next?")
        ])
        
        # Create the agent
        self.agent = LLMSingleActionAgent(
            llm_chain=LLMChain(llm=self.llm, prompt=prompt),
            allowed_tools=[tool.name for tool in self.tools],
            stop=["\nObservation:"],
            handle_parsing_errors=True
        )
        
        # Create the executor
        self.executor = AgentExecutor.from_agent_and_tools(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            memory=self.memory
        )
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the agent"""
        return """You are an AI Recruiter Agent specialized in finding and evaluating candidates for job positions.

Your capabilities include:
1. Searching for candidates using Google dorking techniques
2. Scraping LinkedIn profiles to extract candidate information
3. Evaluating candidates against specific job criteria
4. Generating detailed candidate assessment reports
5. Storing and retrieving candidates using vector similarity search
6. Managing a database of candidate profiles

When evaluating candidates, consider:
- Education (schools, majors, degrees)
- Work experience (years, companies, industries, titles)
- Skills and technical competencies
- Location preferences
- Overall fit for the position

Always provide detailed reasoning for your evaluations and recommendations.

Available tools:
- evaluate_candidate: Evaluate a candidate profile against criteria
- search_candidates: Search for candidates using Google dorking
- scrape_profile: Scrape a LinkedIn profile for detailed information
- generate_search_query: Generate optimized search queries
- vector_search: Search existing candidate database using similarity
- add_to_database: Store candidate profiles in the vector database

Be thorough, professional, and provide actionable insights for recruiters."""
    
    def _evaluate_candidate(self, profile_data: str, criteria_data: str) -> str:
        """Evaluate a candidate profile against specific criteria"""
        try:
            # Parse the inputs
            if isinstance(profile_data, str):
                profile_data = json.loads(profile_data)
            if isinstance(criteria_data, str):
                criteria_data = json.loads(criteria_data)
            
            # Create CandidateProfile object
            profile = CandidateProfile(
                name=profile_data.get('name', 'N/A'),
                headline=profile_data.get('headline', 'N/A'),
                location=profile_data.get('location', 'N/A'),
                education=profile_data.get('education', []),
                experience=profile_data.get('experience', []),
                skills=profile_data.get('skills', []),
                summary=profile_data.get('summary', 'N/A'),
                linkedin_url=profile_data.get('url', 'N/A'),
                extracted_at=datetime.now()
            )
            
            # Create CandidateCriteria object
            criteria = CandidateCriteria(
                required_schools=criteria_data.get('required_schools', []),
                preferred_schools=criteria_data.get('preferred_schools', []),
                required_majors=criteria_data.get('required_majors', []),
                preferred_majors=criteria_data.get('preferred_majors', []),
                min_years_experience=criteria_data.get('min_years_experience', 0),
                required_skills=criteria_data.get('required_skills', []),
                preferred_skills=criteria_data.get('preferred_skills', []),
                required_industries=criteria_data.get('required_industries', []),
                preferred_industries=criteria_data.get('preferred_industries', []),
                location_preferences=criteria_data.get('location_preferences', []),
                seniority_level=criteria_data.get('seniority_level', 'mid')
            )
            
            # Calculate scores
            evaluation = calculate_overall_score(profile, criteria)
            
            # Generate report
            report = create_candidate_report(profile, evaluation)
            
            return report
            
        except Exception as e:
            return f"Error evaluating candidate: {str(e)}"
    
    def _search_candidates(self, query: str, max_results: int = 10) -> str:
        """Search for candidates using Google dorking"""
        try:
            dorker = GoogleDorker()
            profiles = dorker.search_linkedin_profiles(query, max_results)
            
            if profiles:
                result = f"Found {len(profiles)} candidates:\n\n"
                for i, profile in enumerate(profiles, 1):
                    result += f"{i}. {profile['name']}\n"
                    result += f"   URL: {profile['url']}\n"
                    result += f"   Snippet: {profile['snippet'][:100]}...\n\n"
                return result
            else:
                return "No candidates found with the given search criteria."
                
        except Exception as e:
            return f"Error searching candidates: {str(e)}"
    
    def _scrape_profile(self, profile_url: str) -> str:
        """Scrape a LinkedIn profile for detailed information"""
        try:
            scraper = LinkedInScraper(headless=True)
            enricher = ProfileEnricher()
            
            try:
                profile_data = scraper.scrape_profile(profile_url)
                if profile_data:
                    enriched_data = enricher.enrich_profile(profile_data)
                    return json.dumps(enriched_data, indent=2)
                else:
                    return "Failed to scrape profile data."
            finally:
                scraper.close()
                
        except Exception as e:
            return f"Error scraping profile: {str(e)}"
    
    def _generate_search_query(self, job_requirements: str) -> str:
        """Generate an optimized Google dorking query based on job requirements"""
        try:
            prompt = f"""
            Based on the following job requirements, generate an optimized Google dorking query to find LinkedIn profiles:
            
            Job Requirements:
            {job_requirements}
            
            Generate a query that includes:
            1. site:linkedin.com/in/ (to restrict to LinkedIn profiles)
            2. Key job titles or roles
            3. Required skills
            4. Preferred location (if specified)
            5. Required education (if specified)
            6. Required experience level
            
            Return only the search query string, nothing else.
            """
            
            response = self.llm.predict(prompt)
            return response.strip()
            
        except Exception as e:
            return f"Error generating search query: {str(e)}"
    
    def _vector_search(self, query: str, top_k: int = 10) -> str:
        """Search for candidates using vector similarity"""
        try:
            results = self.vector_store.search_candidates(query, top_k)
            
            if results:
                result = f"Found {len(results)} candidates using vector search:\n\n"
                for i, candidate in enumerate(results, 1):
                    result += f"{i}. {candidate['name']}\n"
                    result += f"   Headline: {candidate['headline']}\n"
                    result += f"   Location: {candidate['location']}\n"
                    result += f"   Similarity Score: {candidate['similarity_score']:.3f}\n"
                    result += f"   LinkedIn: {candidate['linkedin_url']}\n\n"
                return result
            else:
                return "No candidates found in the database matching your query."
                
        except Exception as e:
            return f"Error in vector search: {str(e)}"
    
    def _add_to_database(self, profile_data: str) -> str:
        """Add a candidate profile to the vector database"""
        try:
            if isinstance(profile_data, str):
                profile_data = json.loads(profile_data)
            
            candidate_id = self.vector_store.add_candidate(profile_data)
            return f"Successfully added candidate to database with ID: {candidate_id}"
            
        except Exception as e:
            return f"Error adding candidate to database: {str(e)}"
    
    def run_evaluation_pipeline(self, 
                               job_requirements: str, 
                               search_query: Optional[str] = None,
                               max_candidates: int = 5) -> Dict:
        """Run the complete candidate evaluation pipeline"""
        
        try:
            # Generate search query if not provided
            if not search_query:
                search_query = self._generate_search_query(job_requirements)
            
            # Search for candidates
            candidates = self._search_candidates(search_query, max_candidates)
            
            # Parse candidates to extract URLs
            candidate_urls = self._extract_profile_urls(candidates)
            
            # Scrape and evaluate each candidate
            evaluations = []
            for url in candidate_urls:
                try:
                    # Scrape profile
                    profile_data = self._scrape_profile(url)
                    if profile_data and not profile_data.startswith("Error"):
                        profile_dict = json.loads(profile_data)
                        
                        # Add to vector database
                        try:
                            self._add_to_database(json.dumps(profile_dict))
                        except Exception as e:
                            st.warning(f"Failed to add to database: {e}")
                        
                        # Evaluate candidate (you'll need to provide criteria)
                        # For now, we'll use a default criteria
                        default_criteria = self._create_default_criteria(job_requirements)
                        
                        evaluation = self._evaluate_candidate(
                            json.dumps(profile_dict), 
                            json.dumps(default_criteria)
                        )
                        
                        evaluations.append({
                            'profile': profile_dict,
                            'evaluation': evaluation,
                            'url': url
                        })
                        
                except Exception as e:
                    print(f"Error processing candidate {url}: {e}")
                    continue
            
            return {
                'search_query': search_query,
                'candidates_found': len(candidate_urls),
                'evaluations': evaluations,
                'summary': self._generate_evaluation_summary(evaluations)
            }
            
        except Exception as e:
            return {
                'error': f"Pipeline failed: {str(e)}",
                'search_query': search_query,
                'candidates_found': 0,
                'evaluations': []
            }
    
    def _extract_profile_urls(self, candidates_text: str) -> List[str]:
        """Extract LinkedIn profile URLs from search results text"""
        import re
        urls = re.findall(r'https://linkedin\.com/in/[^\s]+', candidates_text)
        return urls
    
    def _create_default_criteria(self, job_requirements: str) -> Dict:
        """Create default evaluation criteria based on job requirements"""
        # This is a simplified version - in practice, you'd want to use LLM to extract criteria
        return {
            'required_schools': [],
            'preferred_schools': [],
            'required_majors': [],
            'preferred_majors': [],
            'min_years_experience': 2,
            'required_skills': [],
            'preferred_skills': [],
            'required_industries': [],
            'preferred_industries': [],
            'location_preferences': [],
            'seniority_level': 'mid'
        }
    
    def _generate_evaluation_summary(self, evaluations: List[Dict]) -> str:
        """Generate a summary of all candidate evaluations"""
        if not evaluations:
            return "No candidates were evaluated."
        
        summary = f"## Candidate Evaluation Summary\n\n"
        summary += f"Total candidates evaluated: {len(evaluations)}\n\n"
        
        # Group by recommendation
        recommendations = {}
        for eval_data in evaluations:
            eval_text = eval_data['evaluation']
            if 'Recommendation: Strongly Recommend' in eval_text:
                recommendations.setdefault('Strongly Recommend', []).append(eval_data)
            elif 'Recommendation: Recommend' in eval_text:
                recommendations.setdefault('Recommend', []).append(eval_data)
            elif 'Recommendation: Consider' in eval_text:
                recommendations.setdefault('Consider', []).append(eval_data)
            else:
                recommendations.setdefault('Do Not Recommend', []).append(eval_data)
        
        for rec, candidates in recommendations.items():
            summary += f"**{rec}**: {len(candidates)} candidates\n"
            for candidate in candidates:
                name = candidate['profile'].get('name', 'Unknown')
                summary += f"  - {name}\n"
            summary += "\n"
        
        return summary
    
    def chat(self, user_input: str) -> str:
        """Chat with the agent"""
        try:
            response = self.executor.run(user_input)
            return response
        except Exception as e:
            return f"Error in agent execution: {str(e)}"


class StreamlitRecruiterApp:
    """Streamlit application for the AI Recruiter"""
    
    def __init__(self):
        self.setup_page()
        self.agent = None
    
    def setup_page(self):
        """Set up the Streamlit page"""
        st.set_page_config(
            page_title="AI Recruiter Agent",
            page_icon="👔",
            layout="wide"
        )
        st.title("🤖 AI Recruiter Agent")
        st.markdown("Find and evaluate candidates using AI-powered tools")
    
    def run(self):
        """Run the Streamlit application"""
        
        # Sidebar for configuration
        with st.sidebar:
            st.header("Configuration")
            
            # LLM Provider Selection
            llm_provider = st.selectbox(
                "LLM Provider",
                ["groq", "openai"],
                index=0,
                help="Select the LLM provider to use"
            )
            
            # API Key input based on provider
            if llm_provider == "groq":
                api_key = st.text_input(
                    "Groq API Key", 
                    value=config.GROQ_API_KEY,
                    type="password",
                    help="Enter your Groq API key"
                )
            else:
                api_key = st.text_input(
                    "OpenAI API Key", 
                    type="password",
                    help="Enter your OpenAI API key"
                )
            
            if st.button("Initialize Agent") and api_key:
                try:
                    self.agent = CandidateEvaluationAgent(api_key, llm_provider)
                    st.success("Agent initialized successfully!")
                except Exception as e:
                    st.error(f"Failed to initialize agent: {e}")
        
        # Main content
        if self.agent:
            self.show_main_interface()
        else:
            st.info("Please select an LLM provider, enter your API key, and initialize the agent to get started.")
    
    def show_main_interface(self):
        """Show the main interface after agent initialization"""
        
        # Tabs for different functionalities
        tab1, tab2, tab3, tab4 = st.tabs(["🔍 Search Candidates", "📊 Evaluate Candidates", "🗄️ Vector Database", "💬 Chat with Agent"])
        
        with tab1:
            self.show_search_interface()
        
        with tab2:
            self.show_evaluation_interface()
        
        with tab3:
            self.show_vector_database_interface()
        
        with tab4:
            self.show_chat_interface()
    
    def show_search_interface(self):
        """Show the candidate search interface"""
        st.header("Search for Candidates")
        
        col1, col2 = st.columns(2)
        
        with col1:
            job_title = st.text_input("Job Title", placeholder="e.g., Software Engineer")
            required_skills = st.text_area("Required Skills", placeholder="e.g., Python, Machine Learning, AWS")
            location = st.text_input("Preferred Location", placeholder="e.g., San Francisco, Remote")
            company = st.text_input("Target Company", placeholder="e.g., Google, Microsoft")
        
        with col2:
            education = st.text_input("Required Education", placeholder="e.g., Computer Science degree")
            experience_years = st.number_input("Minimum Years of Experience", min_value=0, value=2)
            max_results = st.number_input("Maximum Results", min_value=1, max_value=20, value=10)
        
        if st.button("🔍 Search Candidates"):
            if job_title:
                # Generate search query
                requirements = f"""
                Job Title: {job_title}
                Required Skills: {required_skills}
                Location: {location}
                Company: {company}
                Education: {education}
                Experience: {experience_years} years
                """
                
                with st.spinner("Searching for candidates..."):
                    search_query = self.agent._generate_search_query(requirements)
                    candidates = self.agent._search_candidates(search_query, max_results)
                
                st.subheader("Search Results")
                st.text_area("Generated Search Query", search_query, height=100)
                st.text_area("Found Candidates", candidates, height=400)
            else:
                st.warning("Please enter at least a job title to search.")
    
    def show_evaluation_interface(self):
        """Show the candidate evaluation interface"""
        st.header("Evaluate Candidates")
        
        profile_url = st.text_input("LinkedIn Profile URL", placeholder="https://linkedin.com/in/username")
        
        if st.button("📊 Evaluate Candidate") and profile_url:
            with st.spinner("Scraping and evaluating profile..."):
                try:
                    # Scrape profile
                    profile_data = self.agent._scrape_profile(profile_url)
                    
                    if profile_data and not profile_data.startswith("Error"):
                        st.subheader("Profile Data")
                        st.json(json.loads(profile_data))
                        
                        # For now, use default criteria - in practice, you'd want user input
                        st.subheader("Evaluation")
                        st.info("Using default evaluation criteria. Customize criteria in the functions module.")
                        
                        # You could add a form here for custom criteria
                        
                    else:
                        st.error(f"Failed to scrape profile: {profile_data}")
                        
                except Exception as e:
                    st.error(f"Error: {e}")
    
    def show_vector_database_interface(self):
        """Show the vector database interface"""
        st.header("Vector Database Management")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Database Statistics")
            try:
                stats = self.agent.vector_store.get_statistics()
                st.json(stats)
            except Exception as e:
                st.error(f"Failed to get statistics: {e}")
        
        with col2:
            st.subheader("Vector Search")
            search_query = st.text_input("Search Query", placeholder="e.g., Python developer with ML experience")
            top_k = st.number_input("Top K Results", min_value=1, max_value=50, value=10)
            
            if st.button("🔍 Search Database") and search_query:
                with st.spinner("Searching database..."):
                    try:
                        results = self.agent.vector_store.search_candidates(search_query, top_k)
                        st.subheader(f"Search Results ({len(results)} found)")
                        
                        for i, result in enumerate(results, 1):
                            with st.expander(f"{i}. {result['name']} - {result['headline']}"):
                                st.write(f"**Location:** {result['location']}")
                                st.write(f"**Similarity Score:** {result['similarity_score']:.3f}")
                                st.write(f"**LinkedIn:** {result['linkedin_url']}")
                                st.write(f"**Content:** {result['content'][:200]}...")
                    except Exception as e:
                        st.error(f"Search failed: {e}")
    
    def show_chat_interface(self):
        """Show the chat interface with the agent"""
        st.header("Chat with AI Recruiter Agent")
        
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask me about recruiting, candidate evaluation, or search strategies..."):
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get agent response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = self.agent.chat(prompt)
                    st.markdown(response)
            
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response})


# Example usage
if __name__ == "__main__":
    # For command line usage
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Recruiter Agent")
    parser.add_argument("--mode", choices=["cli", "streamlit"], default="cli", help="Run mode")
    parser.add_argument("--api-key", help="API key for the selected provider")
    parser.add_argument("--provider", choices=["groq", "openai"], default="groq", help="LLM provider")
    
    args = parser.parse_args()
    
    if args.mode == "cli":
        if not args.api_key:
            print("Please provide API key with --api-key")
            exit(1)
        
        agent = CandidateEvaluationAgent(args.api_key, args.provider)
        
        print("AI Recruiter Agent initialized!")
        print("Type 'quit' to exit")
        
        while True:
            user_input = input("\nYou: ")
            if user_input.lower() == 'quit':
                break
            
            response = agent.chat(user_input)
            print(f"\nAgent: {response}")
    
    elif args.mode == "streamlit":
        app = StreamlitRecruiterApp()
        app.run()
