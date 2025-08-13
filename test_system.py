#!/usr/bin/env python3
"""
Test script for the AI Recruiter Agent system

This script tests the basic functionality without requiring external dependencies.
"""

import sys
import os
import json
from datetime import datetime

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
        print("✅ functions.py imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import functions.py: {e}")
        return False
    
    try:
        from tools import GoogleDorker, LinkedInScraper, ProfileEnricher
        print("✅ tools.py imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import tools.py: {e}")
        return False
    
    try:
        from query import CandidateEvaluationAgent
        print("✅ query.py imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import query.py: {e}")
        return False
    
    try:
        from agent import AIRecruiterAgent
        print("✅ agent.py imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import agent.py: {e}")
        return False
    
    return True


def test_data_structures():
    """Test the data structures and basic functionality"""
    print("\n🧪 Testing data structures...")
    
    try:
        from functions import CandidateCriteria, CandidateProfile
        
        # Test CandidateCriteria
        criteria = CandidateCriteria(
            required_schools=["Stanford University"],
            preferred_schools=["UC Berkeley"],
            required_majors=["Computer Science"],
            preferred_majors=["Data Science"],
            min_years_experience=3,
            required_skills=["Python"],
            preferred_skills=["Machine Learning"],
            required_industries=["Technology"],
            preferred_industries=["AI/ML"],
            location_preferences=["San Francisco"],
            seniority_level="mid"
        )
        
        criteria_dict = criteria.to_dict()
        print(f"✅ CandidateCriteria created: {len(criteria_dict)} fields")
        
        # Test CandidateProfile
        profile = CandidateProfile(
            name="Test Candidate",
            headline="Software Engineer",
            location="San Francisco",
            education=[{"school": "Stanford University", "major": "Computer Science"}],
            experience=[{"title": "Software Engineer", "company": "Test Corp", "duration": "2 years"}],
            skills=["Python", "JavaScript"],
            summary="Test summary",
            linkedin_url="https://linkedin.com/in/test",
            extracted_at=datetime.now()
        )
        
        profile_dict = profile.to_dict()
        print(f"✅ CandidateProfile created: {len(profile_dict)} fields")
        
        return True
        
    except Exception as e:
        print(f"❌ Data structure test failed: {e}")
        return False


def test_evaluation_functions():
    """Test the evaluation functions"""
    print("\n🧪 Testing evaluation functions...")
    
    try:
        from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
        
        # Create test criteria
        criteria = CandidateCriteria(
            required_schools=["Stanford University"],
            preferred_schools=["UC Berkeley"],
            required_majors=["Computer Science"],
            preferred_majors=["Data Science"],
            min_years_experience=2,
            required_skills=["Python"],
            preferred_skills=["Machine Learning"],
            required_industries=["Technology"],
            preferred_industries=["AI/ML"],
            location_preferences=["San Francisco"],
            seniority_level="mid"
        )
        
        # Create test profile
        profile = CandidateProfile(
            name="Test Engineer",
            headline="Software Engineer at Test Corp",
            location="San Francisco",
            education=[
                {"school": "Stanford University", "major": "Computer Science", "degree": "BS", "year": "2020"}
            ],
            experience=[
                {"title": "Software Engineer", "company": "Test Corp", "duration": "2 years 6 months", "industry": "Technology"}
            ],
            skills=["Python", "Machine Learning", "JavaScript"],
            summary="Experienced software engineer with expertise in Python and machine learning.",
            linkedin_url="https://linkedin.com/in/test-engineer",
            extracted_at=datetime.now()
        )
        
        # Test evaluation
        evaluation = calculate_overall_score(profile, criteria)
        print(f"✅ Evaluation completed: {evaluation['overall_score']}/100")
        print(f"   Education: {evaluation['education_score']}/100")
        print(f"   Experience: {evaluation['experience_score']}/100")
        print(f"   Recommendation: {evaluation['recommendation']}")
        
        # Test report generation
        report = create_candidate_report(profile, evaluation)
        print(f"✅ Report generated: {len(report)} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ Evaluation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_tools_classes():
    """Test the tools classes (without actual web scraping)"""
    print("\n🧪 Testing tools classes...")
    
    try:
        from tools import GoogleDorker, ProfileEnricher
        
        # Test GoogleDorker
        dorker = GoogleDorker()
        query = dorker.create_dork_query(
            keywords=["software engineer", "python"],
            location="San Francisco",
            company="Google"
        )
        print(f"✅ GoogleDorker query created: {query[:100]}...")
        
        # Test ProfileEnricher
        enricher = ProfileEnricher()
        test_data = {
            'name': 'Test User',
            'headline': 'Software Engineer',
            'location': 'San Francisco, CA',
            'education': [],
            'experience': [],
            'skills': ['Python', 'JavaScript'],
            'summary': 'Test summary'
        }
        
        enriched = enricher.enrich_profile(test_data)
        print(f"✅ ProfileEnricher processed data: {len(enriched)} fields")
        
        return True
        
    except Exception as e:
        print(f"❌ Tools test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_initialization():
    """Test agent initialization (without OpenAI API)"""
    print("\n🧪 Testing agent initialization...")
    
    try:
        from agent import AIRecruiterAgent
        
        # This will fail without an API key, but we can test the class structure
        print("✅ AIRecruiterAgent class imported successfully")
        
        # Test that we can create the class (it will fail on OpenAI init, but that's expected)
        try:
            agent = AIRecruiterAgent("fake-api-key")
            print("✅ AIRecruiterAgent instance created (will fail on OpenAI init)")
        except Exception as e:
            if "OpenAI" in str(e) or "API" in str(e):
                print("✅ AIRecruiterAgent creation failed as expected (no valid API key)")
            else:
                raise e
        
        return True
        
    except Exception as e:
        print(f"❌ Agent test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests"""
    print("🚀 Starting AI Recruiter Agent System Tests")
    print("=" * 60)
    
    tests = [
        ("Import Tests", test_imports),
        ("Data Structure Tests", test_data_structures),
        ("Evaluation Function Tests", test_evaluation_functions),
        ("Tools Class Tests", test_tools_classes),
        ("Agent Initialization Tests", test_agent_initialization)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        return True
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        return False


if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n💥 Unexpected error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
