#!/usr/bin/env python3
"""
Simplified AI Recruiter Agent System Tests

This version tests core functionality without LangChain dependencies
"""

import sys
import traceback
from datetime import datetime

def test_imports():
    """Test basic imports"""
    print("🧪 Testing basic imports...")
    
    try:
        from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
        print("✅ functions.py imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import functions.py: {e}")
        return False
    
    try:
        from tools import GoogleDorker, ProfileEnricher
        print("✅ tools.py imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import tools.py: {e}")
        return False

def test_data_structures():
    """Test data structure creation"""
    print("\n🧪 Testing data structures...")
    
    try:
        from functions import CandidateCriteria, CandidateProfile
        
        # Create test criteria
        criteria = CandidateCriteria(
            required_schools=['Stanford University', 'MIT'],
            preferred_schools=['UC Berkeley'],
            required_majors=['Computer Science'],
            preferred_majors=['Software Engineering'],
            min_years_experience=3,
            required_skills=['Python', 'Machine Learning'],
            preferred_skills=['Deep Learning'],
            required_industries=['Technology'],
            preferred_industries=['AI/ML'],
            location_preferences=['San Francisco'],
            seniority_level='senior'
        )
        
        # Create test profile
        profile = CandidateProfile(
            name='Test Candidate',
            headline='Software Engineer',
            location='San Francisco, CA',
            education=[
                {'school': 'Stanford University', 'major': 'Computer Science', 'degree': 'MS', 'year': '2020'}
            ],
            experience=[
                {'title': 'Software Engineer', 'company': 'Google', 'duration': '3 years', 'industry': 'Technology'}
            ],
            skills=['Python', 'Machine Learning', 'TensorFlow'],
            summary='Test candidate profile',
            linkedin_url='https://linkedin.com/in/test',
            extracted_at=datetime.now()
        )
        
        print(f"✅ CandidateCriteria created: {len(criteria.__dict__)} fields")
        print(f"✅ CandidateProfile created: {len(profile.__dict__)} fields")
        return True
        
    except Exception as e:
        print(f"❌ Data structure test failed: {e}")
        traceback.print_exc()
        return False

def test_evaluation_functions():
    """Test evaluation functions"""
    print("\n🧪 Testing evaluation functions...")
    
    try:
        from functions import CandidateCriteria, CandidateProfile, calculate_overall_score, create_candidate_report
        
        # Create test data
        criteria = CandidateCriteria(
            required_schools=['Stanford University', 'MIT'],
            preferred_schools=['UC Berkeley'],
            required_majors=['Computer Science'],
            preferred_majors=['Software Engineering'],
            min_years_experience=3,
            required_skills=['Python', 'Machine Learning'],
            preferred_skills=['Deep Learning'],
            required_industries=['Technology'],
            preferred_industries=['AI/ML'],
            location_preferences=['San Francisco'],
            seniority_level='senior'
        )
        
        profile = CandidateProfile(
            name='Test Candidate',
            headline='Software Engineer',
            location='San Francisco, CA',
            education=[
                {'school': 'Stanford University', 'major': 'Computer Science', 'degree': 'MS', 'year': '2020'}
            ],
            experience=[
                {'title': 'Software Engineer', 'company': 'Google', 'duration': '3 years', 'industry': 'Technology'}
            ],
            skills=['Python', 'Machine Learning', 'TensorFlow'],
            summary='Test candidate profile',
            linkedin_url='https://linkedin.com/in/test',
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
        traceback.print_exc()
        return False

def test_tools_classes():
    """Test tools classes"""
    print("\n🧪 Testing tools classes...")
    
    try:
        from tools import GoogleDorker, ProfileEnricher
        
        # Test GoogleDorker
        dorker = GoogleDorker()
        query = dorker.create_dork_query(
            keywords=['software engineer', 'python'],
            location='San Francisco',
            company='Google'
        )
        print(f"✅ GoogleDorker query created: {query[:80]}...")
        
        # Test ProfileEnricher
        enricher = ProfileEnricher()
        test_data = {
            'name': 'Test User',
            'headline': 'Software Engineer',
            'location': 'San Francisco',
            'education': 'MS Computer Science',
            'experience': '3 years at Google',
            'skills': 'Python, ML',
            'summary': 'Test summary'
        }
        enriched = enricher.enrich_profile(test_data)
        print(f"✅ ProfileEnricher processed data: {len(enriched)} fields")
        
        return True
        
    except Exception as e:
        print(f"❌ Tools test failed: {e}")
        traceback.print_exc()
        return False

def test_vector_store():
    """Test vector store functionality"""
    print("\n🧪 Testing vector store...")
    
    try:
        from vector_store import CandidateVectorStore
        
        # This will test if the imports work
        print("✅ Vector store imports successful")
        return True
        
    except Exception as e:
        print(f"❌ Vector store test failed: {e}")
        print("   Note: This requires API keys and may fail in test environment")
        return False

def run_all_tests():
    """Run all tests"""
    print("🚀 Starting Simplified AI Recruiter Agent System Tests")
    print("=" * 60)
    
    tests = [
        ("Basic Imports", test_imports),
        ("Data Structures", test_data_structures),
        ("Evaluation Functions", test_evaluation_functions),
        ("Tools Classes", test_tools_classes),
        ("Vector Store", test_vector_store)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n==================== {test_name} Tests ====================")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("📊 SIMPLIFIED TEST RESULTS SUMMARY")
    print("=" * 60)
    
    if passed == total:
        print("🎉 All tests passed! Core system is working correctly.")
        print("   LangChain integration can be tested separately.")
    else:
        print(f"⚠️ {passed}/{total} tests passed. Some functionality may have issues.")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed >= 3:
        print("\n✅ Core system is functional! You can now:")
        print("   - Run the demo: python demo.py")
        print("   - Test individual components")
        print("   - Work on LangChain integration separately")
    else:
        print("\n❌ Core system has issues. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
