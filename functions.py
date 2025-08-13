"""
Core Functions for AI Recruiter Agent

This module contains the core data structures and functions for candidate evaluation.
"""

import json
import re
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Union, Any


@dataclass
class CandidateCriteria:
    """Criteria for evaluating candidates"""
    required_schools: List[str]
    preferred_schools: List[str]
    required_majors: List[str]
    preferred_majors: List[str]
    min_years_experience: int
    required_skills: List[str]
    preferred_skills: List[str]
    required_industries: List[str]
    preferred_industries: List[str]
    location_preferences: List[str]
    seniority_level: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CandidateCriteria':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class CandidateProfile:
    """Candidate profile information"""
    name: str
    headline: str
    location: str
    education: List[Dict[str, str]]
    experience: List[Dict[str, str]]
    skills: List[str]
    summary: str
    linkedin_url: str
    extracted_at: datetime
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        data = asdict(self)
        data['extracted_at'] = self.extracted_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CandidateProfile':
        """Create from dictionary"""
        if 'extracted_at' in data and isinstance(data['extracted_at'], str):
            data['extracted_at'] = datetime.fromisoformat(data['extracted_at'])
        return cls(**data)


def extract_education_info(education_text: str) -> List[Dict[str, str]]:
    """Extract structured education information from text"""
    education_items = []
    
    # Simple parsing - in practice, you'd use more sophisticated NLP
    lines = education_text.split('\n')
    current_item = {}
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Look for degree patterns
        if any(degree in line.lower() for degree in ['bachelor', 'master', 'phd', 'bs', 'ms', 'ba', 'ma']):
            if current_item:
                education_items.append(current_item)
            current_item = {'degree': line}
        elif 'university' in line.lower() or 'college' in line.lower() or 'institute' in line.lower():
            current_item['school'] = line
        elif any(year in line for year in ['2024', '2023', '2022', '2021', '2020', '2019', '2018', '2017', '2016', '2015']):
            current_item['year'] = line
        elif current_item and 'school' not in current_item:
            current_item['school'] = line
    
    if current_item:
        education_items.append(current_item)
    
    return education_items


def extract_experience_info(experience_text: str) -> List[Dict[str, str]]:
    """Extract structured experience information from text"""
    experience_items = []
    
    # Simple parsing - in practice, you'd use more sophisticated NLP
    lines = experience_text.split('\n')
    current_item = {}
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Look for job title patterns
        if any(title in line.lower() for title in ['engineer', 'developer', 'scientist', 'manager', 'lead', 'architect']):
            if current_item:
                experience_items.append(current_item)
            current_item = {'title': line}
        elif 'at ' in line.lower() or 'company' in line.lower():
            current_item['company'] = line
        elif any(duration in line.lower() for duration in ['year', 'month', 'yr', 'mo']):
            current_item['duration'] = line
        elif current_item and 'company' not in current_item:
            current_item['company'] = line
    
    if current_item:
        experience_items.append(current_item)
    
    return experience_items


def parse_duration_to_years(duration_text: str) -> float:
    """Parse duration text to years"""
    if not duration_text:
        return 0.0
    
    duration_text = duration_text.lower()
    years = 0.0
    
    # Extract years
    year_match = re.search(r'(\d+(?:\.\d+)?)\s*years?', duration_text)
    if year_match:
        years += float(year_match.group(1))
    
    # Extract months
    month_match = re.search(r'(\d+(?:\.\d+)?)\s*months?', duration_text)
    if month_match:
        years += float(month_match.group(1)) / 12
    
    return years


def calculate_education_score(profile: CandidateProfile, criteria: CandidateCriteria) -> Dict[str, Any]:
    """Calculate education score based on criteria"""
    score = 0
    max_score = 100
    details = []
    
    if not profile.education:
        return {
            'score': 0,
            'max_score': max_score,
            'details': ['No education information available'],
            'breakdown': {}
        }
    
    # Check required schools
    required_school_score = 0
    for edu in profile.education:
        school = edu.get('school', '').lower()
        if any(req_school.lower() in school for req_school in criteria.required_schools):
            required_school_score += 40
            details.append(f"✅ Attended required school: {edu['school']}")
        elif any(pref_school.lower() in school for pref_school in criteria.preferred_schools):
            required_school_score += 30
            details.append(f"✅ Attended preferred school: {edu['school']}")
    
    # Check required majors
    required_major_score = 0
    for edu in profile.education:
        major = edu.get('major', '').lower()
        if any(req_major.lower() in major for req_major in criteria.required_majors):
            required_major_score += 30
            details.append(f"✅ Matches required major: {edu['major']}")
        elif any(pref_major.lower() in major for pref_major in criteria.preferred_majors):
            required_major_score += 20
            details.append(f"✅ Matches preferred major: {edu['major']}")
    
    # Check degree level
    degree_score = 0
    for edu in profile.education:
        degree = edu.get('degree', '').lower()
        if 'phd' in degree or 'doctorate' in degree:
            degree_score += 20
            details.append(f"✅ Advanced degree: {edu['degree']}")
        elif 'master' in degree or 'ms' in degree or 'ma' in degree:
            degree_score += 15
            details.append(f"✅ Graduate degree: {edu['degree']}")
        elif 'bachelor' in degree or 'bs' in degree or 'ba' in degree:
            degree_score += 10
            details.append(f"✅ Undergraduate degree: {edu['degree']}")
    
    # Calculate total education score
    education_score = min(required_school_score + required_major_score + degree_score, max_score)
    
    return {
        'score': education_score,
        'max_score': max_score,
        'details': details,
        'breakdown': {
            'school_score': required_school_score,
            'major_score': required_major_score,
            'degree_score': degree_score
        }
    }


def calculate_experience_score(profile: CandidateProfile, criteria: CandidateCriteria) -> Dict[str, Any]:
    """Calculate experience score based on criteria"""
    score = 0
    max_score = 100
    details = []
    
    if not profile.experience:
        return {
            'score': 0,
            'max_score': max_score,
            'details': ['No experience information available'],
            'breakdown': {}
        }
    
    # Calculate total years of experience
    total_years = 0
    for exp in profile.experience:
        duration = exp.get('duration', '')
        years = parse_duration_to_years(duration)
        total_years += years
    
    # Check minimum experience requirement
    if total_years >= criteria.min_years_experience:
        experience_years_score = min(40, (total_years / criteria.min_years_experience) * 40)
        details.append(f"✅ Meets minimum experience: {total_years:.1f} years")
    else:
        experience_years_score = max(0, (total_years / criteria.min_years_experience) * 40)
        details.append(f"⚠️ Below minimum experience: {total_years:.1f} years (required: {criteria.min_years_experience})")
    
    # Check required skills
    skills_score = 0
    profile_skills = [skill.lower() for skill in profile.skills]
    
    for required_skill in criteria.required_skills:
        if required_skill.lower() in profile_skills:
            skills_score += 20
            details.append(f"✅ Has required skill: {required_skill}")
        else:
            details.append(f"❌ Missing required skill: {required_skill}")
    
    for preferred_skill in criteria.preferred_skills:
        if preferred_skill.lower() in profile_skills:
            skills_score += 10
            details.append(f"✅ Has preferred skill: {preferred_skill}")
    
    # Check industry experience
    industry_score = 0
    for exp in profile.experience:
        industry = exp.get('industry', '').lower()
        if any(req_industry.lower() in industry for req_industry in criteria.required_industries):
            industry_score += 20
            details.append(f"✅ Relevant industry experience: {exp['industry']}")
        elif any(pref_industry.lower() in industry for pref_industry in criteria.preferred_industries):
            industry_score += 15
            details.append(f"✅ Preferred industry experience: {exp['industry']}")
    
    # Calculate total experience score
    experience_score = min(experience_years_score + skills_score + industry_score, max_score)
    
    return {
        'score': experience_score,
        'max_score': max_score,
        'details': details,
        'breakdown': {
            'years_score': experience_years_score,
            'skills_score': skills_score,
            'industry_score': industry_score
        }
    }


def calculate_overall_score(profile: CandidateProfile, criteria: CandidateCriteria) -> Dict[str, Any]:
    """Calculate overall candidate score"""
    
    # Calculate individual scores
    education_result = calculate_education_score(profile, criteria)
    experience_result = calculate_experience_score(profile, criteria)
    
    # Apply weights
    education_weight = 0.3  # 30% weight
    experience_weight = 0.7  # 70% weight
    
    overall_score = (education_result['score'] * education_weight + 
                    experience_result['score'] * experience_weight)
    
    # Determine recommendation
    if overall_score >= 80:
        recommendation = "Recommendation: Strongly Recommend"
    elif overall_score >= 60:
        recommendation = "Recommendation: Recommend"
    elif overall_score >= 40:
        recommendation = "Recommendation: Consider"
    else:
        recommendation = "Recommendation: Do Not Recommend"
    
    return {
        'overall_score': round(overall_score, 1),
        'education_score': education_result['score'],
        'experience_score': experience_result['score'],
        'education_weight': education_weight,
        'experience_weight': experience_weight,
        'recommendation': recommendation,
        'education_details': education_result['details'],
        'experience_details': experience_result['details'],
        'breakdown': {
            'education': education_result['breakdown'],
            'experience': experience_result['breakdown']
        }
    }


def create_candidate_report(profile: CandidateProfile, evaluation: Dict[str, Any]) -> str:
    """Create a comprehensive candidate evaluation report"""
    
    report = f"""# Candidate Evaluation Report

## Candidate Information
- **Name**: {profile.name}
- **Headline**: {profile.headline}
- **Location**: {profile.location}
- **LinkedIn**: {profile.linkedin_url}
- **Evaluation Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overall Assessment
- **Overall Score**: {evaluation['overall_score']}/100
- **Recommendation**: {evaluation['recommendation']}

## Detailed Scoring

### Education Score: {evaluation['education_score']}/100
**Weight**: {evaluation['education_weight'] * 100}%

**Details:**
"""
    
    for detail in evaluation['education_details']:
        report += f"- {detail}\n"
    
    report += f"""
### Experience Score: {evaluation['experience_score']}/100
**Weight**: {evaluation['experience_weight'] * 100}%

**Details:**
"""
    
    for detail in evaluation['experience_details']:
        report += f"- {detail}\n"
    
    report += f"""
## Profile Summary

### Education
"""
    
    for edu in profile.education:
        report += f"- {edu.get('degree', 'N/A')} in {edu.get('major', 'N/A')} from {edu.get('school', 'N/A')} ({edu.get('year', 'N/A')})\n"
    
    report += f"""
### Experience
"""
    
    for exp in profile.experience:
        report += f"- {exp.get('title', 'N/A')} at {exp.get('company', 'N/A')} ({exp.get('industry', 'N/A')}) for {exp.get('duration', 'N/A')}\n"
    
    report += f"""
### Skills
{', '.join(profile.skills)}

### Summary
{profile.summary}

## Next Steps
Based on the {evaluation['recommendation']}, consider the following:

"""
    
    if evaluation['overall_score'] >= 80:
        report += """- **Immediate Action**: Schedule interview as soon as possible
- **Priority**: High - Strong candidate match
- **Recommendation**: Move to next round immediately"""
    elif evaluation['overall_score'] >= 60:
        report += """- **Action**: Schedule interview within the week
- **Priority**: Medium - Good candidate match
- **Recommendation**: Proceed to interview round"""
    elif evaluation['overall_score'] >= 40:
        report += """- **Action**: Consider for future opportunities
- **Priority**: Low - Limited match
- **Recommendation**: Keep in talent pool"""
    else:
        report += """- **Action**: No further action needed
- **Priority**: None - Poor match
- **Recommendation**: Do not pursue"""
    
    report += f"""

---
*Report generated by AI Recruiter Agent*
*Overall Score: {evaluation['overall_score']}/100*
"""
    
    return report


# Example usage
if __name__ == "__main__":
    # Create example criteria
    criteria = CandidateCriteria(
        required_schools=['Stanford University', 'MIT'],
        preferred_schools=['UC Berkeley', 'Carnegie Mellon'],
        required_majors=['Computer Science'],
        preferred_majors=['Software Engineering', 'Data Science'],
        min_years_experience=3,
        required_skills=['Python', 'Machine Learning'],
        preferred_skills=['Deep Learning', 'AWS'],
        required_industries=['Technology'],
        preferred_industries=['AI/ML', 'Software'],
        location_preferences=['San Francisco', 'Remote'],
        seniority_level='senior'
    )
    
    # Create example profile
    profile = CandidateProfile(
        name='John Doe',
        headline='Senior Software Engineer at Google',
        location='San Francisco, CA',
        education=[
            {'school': 'Stanford University', 'major': 'Computer Science', 'degree': 'MS', 'year': '2020'}
        ],
        experience=[
            {'title': 'Software Engineer', 'company': 'Google', 'duration': '3 years', 'industry': 'Technology'}
        ],
        skills=['Python', 'Machine Learning', 'TensorFlow'],
        summary='Experienced software engineer with expertise in ML.',
        linkedin_url='https://linkedin.com/in/johndoe',
        extracted_at=datetime.now()
    )
    
    # Evaluate candidate
    evaluation = calculate_overall_score(profile, criteria)
    
    # Generate report
    report = create_candidate_report(profile, evaluation)
    
    print("Example criteria created successfully!")
    print(json.dumps(criteria.to_dict(), indent=2))
    
    print("\nExample profile created successfully!")
    print(json.dumps(profile.to_dict(), indent=2))
    
    print("\nEvaluation completed successfully!")
    print(f"Overall Score: {evaluation['overall_score']}/100")
    print(f"Recommendation: {evaluation['recommendation']}")
    
    print("\nReport generated successfully!")
    print("=" * 50)
    print(report[:500] + "..." if len(report) > 500 else report)
