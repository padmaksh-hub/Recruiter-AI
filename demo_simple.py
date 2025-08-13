#!/usr/bin/env python3
"""
Simplified AI Recruiter Agent Demo

This version demonstrates core functionality without vector store dependencies
"""

import json
import os
from datetime import datetime
from typing import Dict, List

# Import our custom modules (only the working ones)
from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
from tools import GoogleDorker, ProfileEnricher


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
        'preferred_industries': ['AI/ML', 'Data'],
        'location_preferences': ['San Francisco', 'Los Angeles', 'Palo Alto', 'Cupertino'],
        'seniority_level': 'senior'
    }


def run_demo_evaluation():
    """Run the demo evaluation process"""
    
    print("🤖 AI Recruiter Agent Demo (Simplified Version)")
    print("=" * 60)
    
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
    print("\n" + "=" * 60)
    print("📈 EVALUATION SUMMARY")
    print("=" * 60)
    
    # Group by recommendation
    recommendations = {}
    for eval_data in evaluations:
        eval_text = eval_data['evaluation']['recommendation']
        if 'Recommendation: Strongly Recommend' in eval_text:
            recommendations.setdefault('Strongly Recommend', []).append(eval_data)
        elif 'Recommendation: Recommend' in eval_text:
            recommendations.setdefault('Recommend', []).append(eval_data)
        elif 'Recommendation: Consider' in eval_text:
            recommendations.setdefault('Consider', []).append(eval_data)
        else:
            recommendations.setdefault('Do Not Recommend', []).append(eval_data)
    
    for rec, candidates in recommendations.items():
        print(f"\n**{rec}**: {len(candidates)} candidates")
        for candidate in candidates:
            name = candidate['candidate'].name
            print(f"  - {name}")
    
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
    
    print("\n" + "=" * 60)
    print("💡 USAGE EXAMPLES")
    print("=" * 60)
    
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
    
    print("\n2. Google Dorking Search:")
    print("""
from tools import GoogleDorker

# Initialize dorker
dorker = GoogleDorker()

# Create search query
query = dorker.create_dork_query(
    keywords=['software engineer', 'python'],
    location='San Francisco',
    company='Google'
)
print(query)
""")
    
    print("\n3. Profile Enrichment:")
    print("""
from tools import ProfileEnricher

# Initialize enricher
enricher = ProfileEnricher()

# Enrich profile data
enriched_data = enricher.enrich_profile(raw_profile_data)
print(enriched_data)
""")


if __name__ == "__main__":
    try:
        # Run the evaluation demo
        evaluations = run_demo_evaluation()
        
        # Show usage examples
        show_usage_examples()
        
        print(f"\n🎉 Demo completed! Check the 'demo_results/' directory for exported files.")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
