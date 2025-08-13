#!/usr/bin/env python3
"""
AI Recruiter Agent Demo Script

This script demonstrates the capabilities of the AI Recruiter Agent system
using mock data to avoid actual web scraping during demonstration.
"""

import json
import os
from datetime import datetime
from typing import Dict, List

# Import our custom modules
from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
from vector_store import CandidateVectorStore
from config import config


def create_mock_candidate_profiles() -> List[Dict]:
    """Create mock candidate profiles for demonstration purposes"""
    
    mock_profiles = [
        {
            'name': 'Sarah Johnson',
            'headline': 'Senior Software Engineer at Google',
            'location': 'San Francisco, CA',
            'education': [
                {'school': 'Stanford University', 'major': 'Computer Science', 'degree': 'MS', 'year': '2018'},
                {'school': 'UC Berkeley', 'major': 'Computer Science', 'degree': 'BS', 'year': '2016'}
            ],
            'experience': [
                {'title': 'Senior Software Engineer', 'company': 'Google', 'duration': '3 years 2 months', 'industry': 'Technology'},
                {'title': 'Software Engineer', 'company': 'Microsoft', 'duration': '2 years 1 month', 'industry': 'Technology'},
                {'title': 'Software Engineer Intern', 'company': 'Facebook', 'duration': '6 months', 'industry': 'Technology'}
            ],
            'skills': ['Python', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'AWS', 'Kubernetes'],
            'summary': 'Experienced software engineer with expertise in machine learning and distributed systems. Led development of ML infrastructure serving millions of users.',
            'linkedin_url': 'https://linkedin.com/in/sarah-johnson-mock',
            'extracted_at': datetime.now()
        },
        {
            'name': 'Michael Chen',
            'headline': 'Machine Learning Engineer at OpenAI',
            'location': 'San Francisco, CA',
            'education': [
                {'school': 'MIT', 'major': 'Computer Science', 'degree': 'PhD', 'year': '2020'},
                {'school': 'MIT', 'major': 'Computer Science', 'degree': 'MS', 'year': '2017'},
                {'school': 'MIT', 'major': 'Computer Science', 'degree': 'BS', 'year': '2015'}
            ],
            'experience': [
                {'title': 'Machine Learning Engineer', 'company': 'OpenAI', 'duration': '2 years 8 months', 'industry': 'AI/ML'},
                {'title': 'Research Scientist', 'company': 'DeepMind', 'duration': '1 year 6 months', 'industry': 'AI/ML'},
                {'title': 'ML Research Intern', 'company': 'Google Brain', 'duration': '4 months', 'industry': 'AI/ML'}
            ],
            'skills': ['Python', 'Machine Learning', 'NLP', 'PyTorch', 'Transformers', 'Research'],
            'summary': 'PhD in Computer Science with focus on natural language processing. Published multiple papers in top-tier conferences.',
            'linkedin_url': 'https://linkedin.com/in/michael-chen-mock',
            'extracted_at': datetime.now()
        },
        {
            'name': 'Emily Rodriguez',
            'headline': 'Data Scientist at Netflix',
            'location': 'Los Angeles, CA',
            'education': [
                {'school': 'UC Berkeley', 'major': 'Data Science', 'degree': 'MS', 'year': '2019'},
                {'school': 'UCLA', 'major': 'Statistics', 'degree': 'BS', 'year': '2017'}
            ],
            'experience': [
                {'title': 'Data Scientist', 'company': 'Netflix', 'duration': '2 years 3 months', 'industry': 'Entertainment'},
                {'title': 'Data Analyst', 'company': 'Spotify', 'duration': '1 year 9 months', 'industry': 'Entertainment'},
                {'title': 'Data Science Intern', 'company': 'Amazon', 'duration': '3 months', 'industry': 'Technology'}
            ],
            'skills': ['Python', 'SQL', 'Machine Learning', 'Pandas', 'Scikit-learn', 'A/B Testing'],
            'summary': 'Data scientist with expertise in recommendation systems and user behavior analysis. Improved content discovery algorithms.',
            'linkedin_url': 'https://linkedin.com/in/emily-rodriguez-mock',
            'extracted_at': datetime.now()
        },
        {
            'name': 'David Kim',
            'headline': 'Software Engineer at Apple',
            'location': 'Cupertino, CA',
            'education': [
                {'school': 'Carnegie Mellon University', 'major': 'Software Engineering', 'degree': 'BS', 'year': '2018'}
            ],
            'experience': [
                {'title': 'Software Engineer', 'company': 'Apple', 'duration': '3 years 5 months', 'industry': 'Technology'},
                {'title': 'Software Engineer Intern', 'company': 'Apple', 'duration': '6 months', 'industry': 'Technology'}
            ],
            'skills': ['Swift', 'Objective-C', 'iOS Development', 'Python', 'Git', 'Agile'],
            'summary': 'iOS developer with experience building native applications. Contributed to core iOS features and app store applications.',
            'linkedin_url': 'https://linkedin.com/in/david-kim-mock',
            'extracted_at': datetime.now()
        },
        {
            'name': 'Lisa Wang',
            'headline': 'AI Research Engineer at Tesla',
            'location': 'Palo Alto, CA',
            'education': [
                {'school': 'Harvard University', 'major': 'Computer Science', 'degree': 'MS', 'year': '2019'},
                {'school': 'UC San Diego', 'major': 'Computer Science', 'degree': 'BS', 'year': '2017'}
            ],
            'experience': [
                {'title': 'AI Research Engineer', 'company': 'Tesla', 'duration': '2 years 1 month', 'industry': 'Automotive'},
                {'title': 'Machine Learning Engineer', 'company': 'Uber', 'duration': '1 year 8 months', 'industry': 'Transportation'},
                {'title': 'ML Intern', 'company': 'Waymo', 'duration': '4 months', 'industry': 'Automotive'}
            ],
            'skills': ['Python', 'Machine Learning', 'Computer Vision', 'PyTorch', 'TensorFlow', 'Autonomous Driving'],
            'summary': 'AI engineer specializing in computer vision and autonomous systems. Worked on perception algorithms for self-driving vehicles.',
            'linkedin_url': 'https://linkedin.com/in/lisa-wang-mock',
            'extracted_at': datetime.now()
        }
    ]
    
    return mock_profiles


def create_evaluation_criteria() -> Dict:
    """Create evaluation criteria for a senior software engineer position"""
    
    return {
        'required_schools': ['Stanford University', 'MIT', 'Harvard University', 'UC Berkeley'],
        'preferred_schools': ['Carnegie Mellon University', 'UCLA', 'UC San Diego'],
        'required_majors': ['Computer Science', 'Software Engineering'],
        'preferred_majors': ['Data Science', 'AI/ML', 'Statistics'],
        'min_years_experience': 3,
        'required_skills': ['Python', 'Machine Learning'],
        'preferred_skills': ['Deep Learning', 'NLP', 'Computer Vision', 'AWS', 'TensorFlow', 'PyTorch'],
        'required_industries': ['Technology', 'Software'],
        'preferred_industries': ['AI/ML', 'Data', 'Automotive'],
        'location_preferences': ['San Francisco', 'Los Angeles', 'Palo Alto', 'Cupertino'],
        'seniority_level': 'senior'
    }


def run_demo_evaluation():
    """Run the demo evaluation process"""
    
    print("🤖 AI Recruiter Agent Demo")
    print("=" * 50)
    
    # Show configuration
    print(f"\n🔧 Configuration:")
    print(f"LLM Provider: {config.LLM_PROVIDER}")
    print(f"Embedding Provider: {config.EMBEDDING_PROVIDER}")
    print(f"Vector Store: {config.VECTOR_STORE_PROVIDER}")
    print(f"Education Weight: {config.EDUCATION_WEIGHT}")
    print(f"Experience Weight: {config.EXPERIENCE_WEIGHT}")
    
    # Create mock candidate profiles
    print("\n📋 Creating mock candidate profiles...")
    mock_profiles = create_mock_candidate_profiles()
    print(f"✅ Created {len(mock_profiles)} mock profiles")
    
    # Create evaluation criteria
    print("\n🎯 Setting up evaluation criteria...")
    criteria_dict = create_evaluation_criteria()
    criteria = CandidateCriteria(**criteria_dict)
    print("✅ Evaluation criteria configured")
    
    # Convert mock profiles to CandidateProfile objects
    print("\n🔄 Converting profiles to evaluation format...")
    candidate_objects = []
    for profile_data in mock_profiles:
        candidate = CandidateProfile(**profile_data)
        candidate_objects.append(candidate)
    print("✅ Profiles converted successfully")
    
    # Evaluate each candidate
    print("\n📊 Evaluating candidates...")
    evaluations = []
    
    for i, candidate in enumerate(candidate_objects, 1):
        print(f"\n--- Evaluating Candidate {i}: {candidate.name} ---")
        
        try:
            # Calculate overall score
            evaluation = calculate_overall_score(candidate, criteria)
            
            # Generate report
            report = create_candidate_report(candidate, evaluation)
            
            evaluations.append({
                'candidate': candidate,
                'evaluation': evaluation,
                'report': report
            })
            
            # Display summary
            print(f"Overall Score: {evaluation['overall_score']}/100")
            print(f"Education Score: {evaluation['education_score']}/100")
            print(f"Experience Score: {evaluation['experience_score']}/100")
            print(f"Recommendation: {evaluation['recommendation']}")
            
        except Exception as e:
            print(f"❌ Error evaluating {candidate.name}: {e}")
    
    # Generate summary report
    print("\n" + "=" * 50)
    print("📈 EVALUATION SUMMARY")
    print("=" * 50)
    
    # Group by recommendation
    recommendations = {}
    for eval_data in evaluations:
        rec = eval_data['evaluation']['recommendation']
        if rec not in recommendations:
            recommendations[rec] = []
        recommendations[rec].append(eval_data)
    
    for rec, candidates in recommendations.items():
        print(f"\n{rec}: {len(candidates)} candidates")
        for candidate_data in candidates:
            name = candidate_data['candidate'].name
            score = candidate_data['evaluation']['overall_score']
            print(f"  - {name}: {score}/100")
    
    # Top candidates
    print(f"\n🏆 TOP CANDIDATES (Score ≥ 70)")
    top_candidates = [e for e in evaluations if e['evaluation']['overall_score'] >= 70]
    top_candidates.sort(key=lambda x: x['evaluation']['overall_score'], reverse=True)
    
    for i, candidate_data in enumerate(top_candidates, 1):
        name = candidate_data['candidate'].name
        score = candidate_data['evaluation']['overall_score']
        headline = candidate_data['candidate'].headline
        print(f"{i}. {name} - {score}/100")
        print(f"   {headline}")
    
    # Export results
    print(f"\n💾 Exporting results...")
    export_results(evaluations)
    print("✅ Demo completed successfully!")
    
    return evaluations


def run_vector_store_demo():
    """Run the vector store demonstration"""
    
    print("\n" + "=" * 50)
    print("🗄️ VECTOR STORE DEMONSTRATION")
    print("=" * 50)
    
    try:
        # Initialize vector store
        print("🔧 Initializing vector store...")
        vector_store = CandidateVectorStore()
        print("✅ Vector store initialized successfully")
        
        # Show database statistics
        stats = vector_store.get_statistics()
        print(f"\n📊 Database Statistics:")
        print(json.dumps(stats, indent=2))
        
        # Add mock candidates to vector store
        print(f"\n📥 Adding mock candidates to vector store...")
        mock_profiles = create_mock_candidate_profiles()
        candidate_ids = vector_store.add_candidates_batch(mock_profiles)
        print(f"✅ Added {len(candidate_ids)} candidates to vector store")
        
        # Show updated statistics
        updated_stats = vector_store.get_statistics()
        print(f"📊 Updated Database Statistics:")
        print(json.dumps(updated_stats, indent=2))
        
        # Demonstrate vector search
        print(f"\n🔍 Demonstrating vector search...")
        
        # Search 1: Python developers
        print("\n--- Search: Python developers ---")
        results1 = vector_store.search_candidates("Python developer with machine learning experience", top_k=3)
        for i, result in enumerate(results1, 1):
            print(f"{i}. {result['name']} - Similarity: {result['similarity_score']:.3f}")
        
        # Search 2: Stanford graduates
        print("\n--- Search: Stanford graduates ---")
        results2 = vector_store.search_candidates("Stanford University Computer Science graduate", top_k=3)
        for i, result in enumerate(results2, 1):
            print(f"{i}. {result['name']} - Similarity: {result['similarity_score']:.3f}")
        
        # Search 3: AI/ML engineers
        print("\n--- Search: AI/ML engineers ---")
        results3 = vector_store.search_candidates("AI machine learning engineer with research experience", top_k=3)
        for i, result in enumerate(results3, 1):
            print(f"{i}. {result['name']} - Similarity: {result['similarity_score']:.3f}")
        
        # Export vector store data
        print(f"\n💾 Exporting vector store data...")
        exported_data = vector_store.export_data('json')
        with open('demo_results/vector_store_data.json', 'w', encoding='utf-8') as f:
            f.write(exported_data)
        print("✅ Vector store data exported to 'demo_results/vector_store_data.json'")
        
        print("\n✅ Vector store demonstration completed successfully!")
        
    except Exception as e:
        print(f"❌ Vector store demonstration failed: {e}")
        import traceback
        traceback.print_exc()


def export_results(evaluations: List[Dict]):
    """Export evaluation results to files"""
    
    # Create results directory if it doesn't exist
    os.makedirs('demo_results', exist_ok=True)
    
    # Export detailed reports
    for eval_data in evaluations:
        candidate = eval_data['candidate']
        filename = f"demo_results/{candidate.name.replace(' ', '_')}_evaluation.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(eval_data['report'])
    
    # Export summary JSON
    summary_data = []
    for eval_data in evaluations:
        summary_data.append({
            'name': eval_data['candidate'].name,
            'headline': eval_data['candidate'].headline,
            'overall_score': eval_data['evaluation']['overall_score'],
            'education_score': eval_data['evaluation']['education_score'],
            'experience_score': eval_data['evaluation']['experience_score'],
            'recommendation': eval_data['evaluation']['recommendation']
        })
    
    with open('demo_results/evaluation_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, indent=2)
    
    print(f"📁 Results exported to 'demo_results/' directory")


def show_usage_examples():
    """Show examples of how to use the system"""
    
    print("\n" + "=" * 50)
    print("💡 USAGE EXAMPLES")
    print("=" * 50)
    
    print("\n1. Basic Candidate Evaluation:")
    print("""
from functions import CandidateCriteria, CandidateProfile, calculate_overall_score

# Create criteria
criteria = CandidateCriteria(
    required_schools=['Stanford University'],
    required_majors=['Computer Science'],
    min_years_experience=3,
    required_skills=['Python']
)

# Evaluate candidate
evaluation = calculate_overall_score(candidate_profile, criteria)
print(f"Score: {evaluation['overall_score']}/100")
""")
    
    print("\n2. Vector Store Integration:")
    print("""
from vector_store import CandidateVectorStore

# Initialize vector store
vector_store = CandidateVectorStore()

# Add candidate
candidate_id = vector_store.add_candidate(profile_data)

# Search candidates
results = vector_store.search_candidates("Python developer", top_k=5)
""")
    
    print("\n3. Using Groq LLM:")
    print("""
from query import CandidateEvaluationAgent

# Initialize with Groq
agent = CandidateEvaluationAgent(api_key="your-groq-key", llm_provider="groq")

# Generate search query
query = agent._generate_search_query("Senior Python developer with ML experience")
""")
    
    print("\n4. Complete Recruitment Campaign:")
    print("""
from agent import AIRecruiterAgent

agent = AIRecruiterAgent(api_key="your-key", llm_provider="groq")

result = agent.run_recruitment_campaign(
    job_requirements=job_reqs,
    search_strategy=search_strategy,
    evaluation_criteria=eval_criteria
)
""")


if __name__ == "__main__":
    try:
        # Run the evaluation demo
        evaluations = run_demo_evaluation()
        
        # Run the vector store demo
        run_vector_store_demo()
        
        # Show usage examples
        show_usage_examples()
        
        print(f"\n🎉 Demo completed! Check the 'demo_results/' directory for exported files.")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
