import os
import json
import asyncio
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd
import streamlit as st

# Import our custom modules
from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
from tools import GoogleDorker, LinkedInScraper, ProfileEnricher
from query import CandidateEvaluationAgent, StreamlitRecruiterApp
from vector_store import CandidateVectorStore
from config import config


class AIRecruiterAgent:
    """Main AI Recruiter Agent that orchestrates the entire recruitment process"""
    
    def __init__(self, api_key: Optional[str] = None, llm_provider: Optional[str] = None):
        self.config = config
        self.llm_provider = llm_provider or self.config.LLM_PROVIDER
        self.api_key = api_key or self._get_api_key()
        
        # Initialize components
        self.evaluation_agent = CandidateEvaluationAgent(self.api_key, self.llm_provider)
        self.dorker = GoogleDorker()
        self.scraper = LinkedInScraper(headless=self.config.SELENIUM_HEADLESS)
        self.enricher = ProfileEnricher()
        self.vector_store = CandidateVectorStore()
        
        # Initialize storage for candidates and evaluations
        self.candidates = []
        self.evaluations = []
        self.search_history = []
        
        # Set up LangSmith tracing if enabled
        if self.config.LANGSMITH_TRACING:
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_API_KEY"] = self.config.LANGSMITH_API_KEY
            os.environ["LANGCHAIN_PROJECT"] = self.config.LANGSMITH_PROJECT
    
    def _get_api_key(self) -> str:
        """Get the appropriate API key based on LLM provider"""
        if self.llm_provider == 'groq':
            api_key = self.config.GROQ_API_KEY
            if not api_key:
                raise ValueError("GROQ_API_KEY is required when using Groq as LLM provider")
            return api_key
        elif self.llm_provider == 'openai':
            api_key = self.config.OPENAI_API_KEY
            if not api_key:
                raise ValueError("OPENAI_API_KEY is required when using OpenAI as LLM provider")
            return api_key
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")
    
    def run_recruitment_campaign(self, 
                                job_requirements: Dict,
                                search_strategy: Dict,
                                evaluation_criteria: Dict) -> Dict:
        """Run a complete recruitment campaign"""
        
        try:
            campaign_id = f"campaign_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            st.info(f"🚀 Starting recruitment campaign: {campaign_id}")
            st.info(f"Using {self.llm_provider.upper()} LLM and {self.config.EMBEDDING_PROVIDER.upper()} embeddings")
            
            # Step 1: Generate search queries
            search_queries = self._generate_search_queries(job_requirements, search_strategy)
            
            # Step 2: Search for candidates
            all_candidates = []
            for query in search_queries:
                candidates = self._search_candidates(query, search_strategy.get('max_results_per_query', 10))
                all_candidates.extend(candidates)
            
            # Step 3: Deduplicate candidates
            unique_candidates = self._deduplicate_candidates(all_candidates)
            
            # Step 4: Scrape detailed profiles
            detailed_profiles = self._scrape_candidate_profiles(unique_candidates)
            
            # Step 5: Add profiles to vector database
            self._add_profiles_to_database(detailed_profiles)
            
            # Step 6: Evaluate candidates
            evaluations = self._evaluate_candidates(detailed_profiles, evaluation_criteria)
            
            # Step 7: Generate campaign report
            campaign_report = self._generate_campaign_report(
                campaign_id, job_requirements, search_strategy, 
                unique_candidates, evaluations
            )
            
            # Store results
            self.candidates.extend(unique_candidates)
            self.evaluations.extend(evaluations)
            self.search_history.append({
                'campaign_id': campaign_id,
                'timestamp': datetime.now().isoformat(),
                'queries': search_queries,
                'candidates_found': len(unique_candidates),
                'evaluations_completed': len(evaluations),
                'llm_provider': self.llm_provider,
                'embedding_provider': self.config.EMBEDDING_PROVIDER
            })
            
            return {
                'campaign_id': campaign_id,
                'status': 'completed',
                'candidates_found': len(unique_candidates),
                'evaluations_completed': len(evaluations),
                'llm_provider': self.llm_provider,
                'embedding_provider': self.config.EMBEDDING_PROVIDER,
                'report': campaign_report
            }
            
        except Exception as e:
            st.error(f"❌ Campaign failed: {str(e)}")
            return {
                'campaign_id': campaign_id if 'campaign_id' in locals() else 'unknown',
                'status': 'failed',
                'error': str(e)
            }
    
    def _generate_search_queries(self, job_requirements: Dict, search_strategy: Dict) -> List[str]:
        """Generate multiple search queries for comprehensive candidate discovery"""
        
        queries = []
        
        # Base query with job title and skills
        base_keywords = [job_requirements.get('job_title', '')]
        base_keywords.extend(job_requirements.get('required_skills', []))
        
        # Query 1: Basic search
        query1 = self.dorker.create_dork_query(
            keywords=base_keywords,
            location=job_requirements.get('location'),
            company=job_requirements.get('target_company')
        )
        queries.append(query1)
        
        # Query 2: Education-focused search
        if job_requirements.get('required_education'):
            query2 = self.dorker.create_dork_query(
                keywords=base_keywords,
                school=job_requirements.get('required_education'),
                location=job_requirements.get('location')
            )
            queries.append(query2)
        
        # Query 3: Experience-focused search
        if job_requirements.get('min_experience'):
            query3 = self.dorker.create_dork_query(
                keywords=base_keywords + [f"{job_requirements['min_experience']}+ years"],
                location=job_requirements.get('location')
            )
            queries.append(query3)
        
        # Query 4: Industry-specific search
        if job_requirements.get('target_industry'):
            query4 = self.dorker.create_dork_query(
                keywords=base_keywords,
                company=job_requirements.get('target_industry'),
                location=job_requirements.get('location')
            )
            queries.append(query4)
        
        return queries
    
    def _search_candidates(self, query: str, max_results: int) -> List[Dict]:
        """Search for candidates using a specific query"""
        
        st.info(f"🔍 Searching with query: {query[:100]}...")
        
        try:
            candidates = self.dorker.search_linkedin_profiles(query, max_results)
            st.success(f"✅ Found {len(candidates)} candidates")
            return candidates
        except Exception as e:
            st.error(f"❌ Search failed: {str(e)}")
            return []
    
    def _deduplicate_candidates(self, candidates: List[Dict]) -> List[Dict]:
        """Remove duplicate candidates based on LinkedIn URL"""
        
        unique_candidates = []
        seen_urls = set()
        
        for candidate in candidates:
            if candidate['url'] not in seen_urls:
                unique_candidates.append(candidate)
                seen_urls.add(candidate['url'])
        
        st.info(f"🔄 Deduplication: {len(candidates)} → {len(unique_candidates)} unique candidates")
        return unique_candidates
    
    def _scrape_candidate_profiles(self, candidates: List[Dict]) -> List[Dict]:
        """Scrape detailed profile information for all candidates"""
        
        detailed_profiles = []
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, candidate in enumerate(candidates):
            status_text.text(f"Scraping profile {i+1}/{len(candidates)}: {candidate['name']}")
            
            try:
                profile_data = self.scraper.scrape_profile(candidate['url'])
                if profile_data:
                    enriched_data = self.enricher.enrich_profile(profile_data)
                    enriched_data['search_metadata'] = {
                        'discovered_via': candidate.get('snippet', ''),
                        'search_rank': i + 1
                    }
                    detailed_profiles.append(enriched_data)
                    st.success(f"✅ Scraped: {candidate['name']}")
                else:
                    st.warning(f"⚠️ Failed to scrape: {candidate['name']}")
                    
            except Exception as e:
                st.error(f"❌ Error scraping {candidate['name']}: {str(e)}")
            
            progress_bar.progress((i + 1) / len(candidates))
        
        progress_bar.empty()
        status_text.empty()
        
        st.success(f"🎯 Successfully scraped {len(detailed_profiles)} profiles")
        return detailed_profiles
    
    def _add_profiles_to_database(self, profiles: List[Dict]):
        """Add candidate profiles to the vector database"""
        try:
            st.info("🗄️ Adding profiles to vector database...")
            
            # Add profiles in batch
            candidate_ids = self.vector_store.add_candidates_batch(profiles)
            
            st.success(f"✅ Added {len(candidate_ids)} profiles to vector database")
            
            # Show database statistics
            stats = self.vector_store.get_statistics()
            st.info(f"Database now contains {stats.get('total_vector_count', 0)} candidates")
            
        except Exception as e:
            st.error(f"❌ Failed to add profiles to database: {str(e)}")
    
    def _evaluate_candidates(self, profiles: List[Dict], criteria: Dict) -> List[Dict]:
        """Evaluate all candidates against the specified criteria"""
        
        evaluations = []
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, profile in enumerate(profiles):
            status_text.text(f"Evaluating candidate {i+1}/{len(profiles)}: {profile.get('name', 'Unknown')}")
            
            try:
                evaluation = self.evaluation_agent._evaluate_candidate(
                    json.dumps(profile),
                    json.dumps(criteria)
                )
                
                evaluations.append({
                    'profile': profile,
                    'evaluation': evaluation,
                    'evaluated_at': datetime.now().isoformat()
                })
                
                st.success(f"✅ Evaluated: {profile.get('name', 'Unknown')}")
                
            except Exception as e:
                st.error(f"❌ Error evaluating {profile.get('name', 'Unknown')}: {str(e)}")
            
            progress_bar.progress((i + 1) / len(profiles))
        
        progress_bar.empty()
        status_text.empty()
        
        st.success(f"📊 Completed evaluations for {len(evaluations)} candidates")
        return evaluations
    
    def _generate_campaign_report(self, 
                                 campaign_id: str,
                                 job_requirements: Dict,
                                 search_strategy: Dict,
                                 candidates: List[Dict],
                                 evaluations: List[Dict]) -> str:
        """Generate a comprehensive campaign report"""
        
        report = f"""
# Recruitment Campaign Report

## Campaign Information
- **Campaign ID**: {campaign_id}
- **Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Status**: Completed
- **LLM Provider**: {self.llm_provider.upper()}
- **Embedding Provider**: {self.config.EMBEDDING_PROVIDER.upper()}
- **Vector Store**: {self.config.VECTOR_STORE_PROVIDER.upper()}

## Job Requirements
- **Position**: {job_requirements.get('job_title', 'N/A')}
- **Required Skills**: {', '.join(job_requirements.get('required_skills', []))}
- **Location**: {job_requirements.get('location', 'N/A')}
- **Experience**: {job_requirements.get('min_experience', 'N/A')} years
- **Education**: {job_requirements.get('required_education', 'N/A')}

## Search Strategy
- **Queries Generated**: {len(search_strategy.get('queries', []))}
- **Max Results per Query**: {search_strategy.get('max_results_per_query', 'N/A')}
- **Total Candidates Found**: {len(candidates)}

## Candidate Analysis
"""
        
        # Group candidates by recommendation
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
        
        for rec, candidates_list in recommendations.items():
            report += f"\n### {rec}\n"
            report += f"**Count**: {len(candidates_list)}\n\n"
            
            for candidate in candidates_list:
                name = candidate['profile'].get('name', 'Unknown')
                headline = candidate['profile'].get('headline', 'N/A')
                location = candidate['profile'].get('location', 'N/A')
                linkedin_url = candidate['profile'].get('url', 'N/A')
                
                report += f"- **{name}** - {headline}\n"
                report += f"  - Location: {location}\n"
                report += f"  - LinkedIn: {linkedin_url}\n\n"
        
        # Add summary statistics
        report += f"""
## Summary Statistics
- **Total Candidates**: {len(candidates)}
- **Strongly Recommend**: {len(recommendations.get('Strongly Recommend', []))}
- **Recommend**: {len(recommendations.get('Recommend', []))}
- **Consider**: {len(recommendations.get('Consider', []))}
- **Do Not Recommend**: {len(recommendations.get('Do Not Recommend', []))}

## Vector Database Status
- **Provider**: {self.config.VECTOR_STORE_PROVIDER.upper()}
- **Embeddings**: {self.config.EMBEDDING_PROVIDER.upper()}
- **Profiles Stored**: {len(candidates)}

## Next Steps
1. Review strongly recommended candidates
2. Schedule interviews with top candidates
3. Request additional information if needed
4. Follow up with recommended candidates
5. Consider expanding search if insufficient candidates found
6. Use vector search for similar candidate discovery

---
Report generated by AI Recruiter Agent using {self.llm_provider.upper()} LLM
"""
        
        return report
    
    def search_vector_database(self, query: str, top_k: Optional[int] = None, filters: Optional[Dict] = None) -> List[Dict]:
        """Search the vector database for candidates"""
        try:
            # Handle None values by providing defaults
            actual_top_k = top_k if top_k is not None else self.config.TOP_K_RESULTS
            actual_filters = filters if filters is not None else {}
            
            results = self.vector_store.search_candidates(query, actual_top_k, actual_filters)
            return results
        except Exception as e:
            st.error(f"❌ Vector search failed: {str(e)}")
            return []
    
    def get_database_statistics(self) -> Dict:
        """Get statistics about the vector database"""
        try:
            stats = self.vector_store.get_statistics()
            return stats if stats else {}
        except Exception as e:
            st.error(f"❌ Failed to get database statistics: {str(e)}")
            return {}
    
    def export_results(self, format: str = 'json') -> str:
        """Export campaign results in specified format"""
        
        if format.lower() == 'json':
            return json.dumps({
                'candidates': self.candidates,
                'evaluations': self.evaluations,
                'search_history': self.search_history,
                'llm_provider': self.llm_provider,
                'embedding_provider': self.config.EMBEDDING_PROVIDER,
                'vector_store_provider': self.config.VECTOR_STORE_PROVIDER
            }, indent=2)
        
        elif format.lower() == 'csv':
            # Create candidate dataframe
            candidate_data = []
            for candidate in self.candidates:
                candidate_data.append({
                    'name': candidate.get('name', ''),
                    'headline': candidate.get('headline', ''),
                    'location': candidate.get('location', ''),
                    'linkedin_url': candidate.get('url', ''),
                    'snippet': candidate.get('snippet', '')
                })
            
            df = pd.DataFrame(candidate_data)
            csv_result = df.to_csv(index=False)
            return csv_result if csv_result is not None else ""
        
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def get_top_candidates(self, top_n: int = 5, recommendation_filter: str = "") -> List[Dict]:
        """Get top candidates based on evaluation scores"""
        
        if not self.evaluations:
            return []
        
        # Filter by recommendation if specified
        if recommendation_filter:
            filtered_evaluations = [
                eval_data for eval_data in self.evaluations
                if recommendation_filter in eval_data['evaluation']
            ]
        else:
            filtered_evaluations = self.evaluations
        
        # Sort by overall score (extract from evaluation text)
        def extract_score(eval_data):
            eval_text = eval_data['evaluation']
            # Look for overall score in the evaluation text
            import re
            score_match = re.search(r'Overall Score: (\d+(?:\.\d+)?)', eval_text)
            if score_match:
                return float(score_match.group(1))
            return 0.0
        
        sorted_evaluations = sorted(
            filtered_evaluations,
            key=extract_score,
            reverse=True
        )
        
        return sorted_evaluations[:top_n]
    
    def cleanup(self):
        """Clean up resources"""
        if self.scraper:
            self.scraper.close()


# Example usage and testing
if __name__ == "__main__":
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
        
        # Example usage
        agent = AIRecruiterAgent(args.api_key, args.provider)
        
        try:
            # Example job requirements
            job_reqs = {
                'job_title': 'Senior Software Engineer',
                'required_skills': ['Python', 'Machine Learning', 'AWS'],
                'location': 'San Francisco',
                'min_experience': 5,
                'required_education': 'Computer Science',
                'target_company': 'Google',
                'target_industry': 'Technology'
            }
            
            # Example search strategy
            search_strategy = {
                'max_results_per_query': 10,
                'queries': []
            }
            
            # Example evaluation criteria
            eval_criteria = {
                'required_schools': ['Stanford University', 'MIT', 'Harvard University'],
                'preferred_schools': ['UC Berkeley', 'Carnegie Mellon'],
                'required_majors': ['Computer Science', 'Software Engineering'],
                'preferred_majors': ['Data Science', 'AI/ML'],
                'min_years_experience': 5,
                'required_skills': ['Python', 'Machine Learning'],
                'preferred_skills': ['Deep Learning', 'NLP', 'AWS'],
                'required_industries': ['Technology', 'Software'],
                'preferred_industries': ['AI/ML', 'Data'],
                'location_preferences': ['San Francisco', 'New York', 'Remote'],
                'seniority_level': 'senior'
            }
            
            print("🚀 Starting recruitment campaign...")
            result = agent.run_recruitment_campaign(job_reqs, search_strategy, eval_criteria)
            
            print(f"Campaign completed: {result}")
            
            # Get top candidates
            top_candidates = agent.get_top_candidates(top_n=3)
            print(f"\nTop 3 candidates: {len(top_candidates)}")
            
            # Show database statistics
            stats = agent.get_database_statistics()
            print(f"\nDatabase statistics: {stats}")
            
        finally:
            agent.cleanup()
    
    elif args.mode == "streamlit":
        app = StreamlitRecruiterApp()
        app.run()
