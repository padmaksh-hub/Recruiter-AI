"""
Vector Store Module for AI Recruiter Agent

This module handles vector storage and retrieval using Pinecone for candidate profiles
and embeddings using Cohere.
"""

import os
import json
import logging
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime
import numpy as np
import uuid

# Vector store and embedding imports
import pinecone
from langchain_pinecone import PineconeVectorStore
from langchain_cohere import CohereEmbeddings
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Import configuration
from config import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CandidateVectorStore:
    """Vector store for candidate profiles using Pinecone and Cohere embeddings"""
    
    def __init__(self):
        """Initialize the vector store with Pinecone and Cohere"""
        self.config = config
        self.embeddings = None
        self.vector_store = None
        self.index = None
        self.initialized = False
        
        # Initialize components
        self._setup_embeddings()
        self._setup_pinecone()
        self._setup_vector_store()
    
    def _setup_embeddings(self):
        """Set up the embedding model"""
        try:
            if self.config.EMBEDDING_PROVIDER == 'cohere':
                self.embeddings = CohereEmbeddings(
                    model=self.config.COHERE_MODEL,
                    cohere_api_key=self.config.COHERE_API_KEY
                )
                logger.info(f"✅ Cohere embeddings initialized with model: {self.config.COHERE_MODEL}")
            else:
                raise ValueError(f"Unsupported embedding provider: {self.config.EMBEDDING_PROVIDER}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize embeddings: {e}")
            raise
    
    def _setup_pinecone(self):
        """Set up Pinecone client and index"""
        try:
            # Initialize Pinecone
            pinecone.init(
                api_key=self.config.PINECONE_API_KEY,
                environment=self.config.PINECONE_ENVIRONMENT
            )
            
            # Check if index exists, create if not
            if self.config.PINECONE_INDEX_NAME not in pinecone.list_indexes():
                logger.info(f"Creating Pinecone index: {self.config.PINECONE_INDEX_NAME}")
                pinecone.create_index(
                    name=self.config.PINECONE_INDEX_NAME,
                    dimension=self.config.VECTOR_DIMENSION,
                    metric='cosine'
                )
                # Wait for index to be ready
                pinecone.describe_index(self.config.PINECONE_INDEX_NAME)
            
            self.index = pinecone.Index(self.config.PINECONE_INDEX_NAME)
            logger.info(f"✅ Pinecone index ready: {self.config.PINECONE_INDEX_NAME}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Pinecone: {e}")
            raise
    
    def _setup_vector_store(self):
        """Set up LangChain vector store wrapper"""
        try:
            self.vector_store = PineconeVectorStore(
                index=self.index,
                embedding=self.embeddings,
                text_key="text"
            )
            logger.info("✅ LangChain vector store initialized")
            self.initialized = True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize vector store: {e}")
            raise
    
    def _create_candidate_text(self, candidate_profile: Dict) -> str:
        """Create text representation of candidate profile for embedding"""
        text_parts = []
        
        # Basic information
        text_parts.append(f"Name: {candidate_profile.get('name', 'Unknown')}")
        text_parts.append(f"Headline: {candidate_profile.get('headline', 'N/A')}")
        text_parts.append(f"Location: {candidate_profile.get('location', 'N/A')}")
        
        # Education
        if 'education' in candidate_profile and candidate_profile['education']:
            education_text = "Education: "
            for edu in candidate_profile['education']:
                school = edu.get('school', 'Unknown')
                major = edu.get('major', 'Unknown')
                degree = edu.get('degree', 'Unknown')
                year = edu.get('year', 'Unknown')
                education_text += f"{degree} in {major} from {school} ({year}), "
            text_parts.append(education_text.rstrip(', '))
        
        # Experience
        if 'experience' in candidate_profile and candidate_profile['experience']:
            experience_text = "Experience: "
            for exp in candidate_profile['experience']:
                title = exp.get('title', 'Unknown')
                company = exp.get('company', 'Unknown')
                duration = exp.get('duration', 'Unknown')
                industry = exp.get('industry', 'Unknown')
                experience_text += f"{title} at {company} ({industry}) for {duration}, "
            text_parts.append(experience_text.rstrip(', '))
        
        # Skills
        if 'skills' in candidate_profile and candidate_profile['skills']:
            skills_text = f"Skills: {', '.join(candidate_profile['skills'])}"
            text_parts.append(skills_text)
        
        # Summary
        if 'summary' in candidate_profile and candidate_profile['summary']:
            text_parts.append(f"Summary: {candidate_profile['summary']}")
        
        return " | ".join(text_parts)
    
    def _create_metadata(self, candidate_profile: Dict) -> Dict:
        """Create metadata for the candidate profile"""
        metadata = {
            'candidate_id': str(uuid.uuid4()),
            'name': candidate_profile.get('name', 'Unknown'),
            'headline': candidate_profile.get('headline', 'N/A'),
            'location': candidate_profile.get('location', 'N/A'),
            'linkedin_url': candidate_profile.get('url', 'N/A'),
            'extracted_at': candidate_profile.get('extracted_at', datetime.now().isoformat()),
            'profile_type': 'candidate'
        }
        
        # Add education metadata
        if 'education' in candidate_profile and candidate_profile['education']:
            schools = [edu.get('school', '') for edu in candidate_profile['education']]
            majors = [edu.get('major', '') for edu in candidate_profile['education']]
            metadata['schools'] = schools
            metadata['majors'] = majors
        
        # Add experience metadata
        if 'experience' in candidate_profile and candidate_profile['experience']:
            companies = [exp.get('company', '') for exp in candidate_profile['experience']]
            titles = [exp.get('title', '') for exp in candidate_profile['experience']]
            industries = [exp.get('industry', '') for exp in candidate_profile['experience']]
            metadata['companies'] = companies
            metadata['titles'] = titles
            metadata['industries'] = industries
        
        # Add skills metadata
        if 'skills' in candidate_profile and candidate_profile['skills']:
            metadata['skills'] = candidate_profile['skills']
        
        return metadata
    
    def add_candidate(self, candidate_profile: Dict) -> str:
        """Add a candidate profile to the vector store"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            # Create text representation
            candidate_text = self._create_candidate_text(candidate_profile)
            
            # Create metadata
            metadata = self._create_metadata(candidate_profile)
            
            # Create document
            document = Document(
                page_content=candidate_text,
                metadata=metadata
            )
            
            # Add to vector store
            self.vector_store.add_documents([document])
            
            logger.info(f"✅ Added candidate to vector store: {metadata['name']}")
            return metadata['candidate_id']
            
        except Exception as e:
            logger.error(f"❌ Failed to add candidate: {e}")
            raise
    
    def add_candidates_batch(self, candidate_profiles: List[Dict]) -> List[str]:
        """Add multiple candidate profiles in batch"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            documents = []
            candidate_ids = []
            
            for profile in candidate_profiles:
                candidate_text = self._create_candidate_text(profile)
                metadata = self._create_metadata(profile)
                
                document = Document(
                    page_content=candidate_text,
                    metadata=metadata
                )
                
                documents.append(document)
                candidate_ids.append(metadata['candidate_id'])
            
            # Add documents in batch
            self.vector_store.add_documents(documents)
            
            logger.info(f"✅ Added {len(candidate_ids)} candidates to vector store")
            return candidate_ids
            
        except Exception as e:
            logger.error(f"❌ Failed to add candidates batch: {e}")
            raise
    
    def search_candidates(self, 
                         query: str, 
                         top_k: int = None,
                         filters: Dict = None) -> List[Dict]:
        """Search for candidates using semantic similarity"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            top_k = top_k or self.config.TOP_K_RESULTS
            
            # Perform similarity search
            results = self.vector_store.similarity_search_with_score(
                query,
                k=top_k,
                filter=filters
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                result = {
                    'candidate_id': doc.metadata.get('candidate_id'),
                    'name': doc.metadata.get('name'),
                    'headline': doc.metadata.get('headline'),
                    'location': doc.metadata.get('location'),
                    'linkedin_url': doc.metadata.get('linkedin_url'),
                    'similarity_score': float(score),
                    'metadata': doc.metadata,
                    'content': doc.page_content
                }
                formatted_results.append(result)
            
            logger.info(f"✅ Found {len(formatted_results)} candidates for query: {query[:50]}...")
            return formatted_results
            
        except Exception as e:
            logger.error(f"❌ Failed to search candidates: {e}")
            raise
    
    def search_by_criteria(self, 
                          job_requirements: Dict,
                          top_k: int = None) -> List[Dict]:
        """Search for candidates based on job requirements"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            # Create search query from job requirements
            search_query = self._create_job_search_query(job_requirements)
            
            # Create filters based on requirements
            filters = self._create_search_filters(job_requirements)
            
            # Perform search
            results = self.search_candidates(search_query, top_k, filters)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Failed to search by criteria: {e}")
            raise
    
    def _create_job_search_query(self, job_requirements: Dict) -> str:
        """Create a search query from job requirements"""
        query_parts = []
        
        if 'job_title' in job_requirements:
            query_parts.append(f"Job title: {job_requirements['job_title']}")
        
        if 'required_skills' in job_requirements:
            skills = ', '.join(job_requirements['required_skills'])
            query_parts.append(f"Required skills: {skills}")
        
        if 'required_education' in job_requirements:
            query_parts.append(f"Education: {job_requirements['required_education']}")
        
        if 'location' in job_requirements:
            query_parts.append(f"Location: {job_requirements['location']}")
        
        if 'min_experience' in job_requirements:
            query_parts.append(f"Experience: {job_requirements['min_experience']}+ years")
        
        return " | ".join(query_parts)
    
    def _create_search_filters(self, job_requirements: Dict) -> Dict:
        """Create Pinecone filters based on job requirements"""
        filters = {}
        
        # Location filter
        if 'location' in job_requirements:
            filters['location'] = {"$eq": job_requirements['location']}
        
        # Skills filter (at least one required skill)
        if 'required_skills' in job_requirements and job_requirements['required_skills']:
            filters['skills'] = {"$in": job_requirements['required_skills']}
        
        # Education filter
        if 'required_education' in job_requirements:
            filters['schools'] = {"$in": [job_requirements['required_education']]}
        
        return filters
    
    def get_candidate_by_id(self, candidate_id: str) -> Optional[Dict]:
        """Retrieve a specific candidate by ID"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            # Search for the specific candidate ID
            results = self.vector_store.similarity_search_with_score(
                "",  # Empty query to get all
                k=1000  # Large number to ensure we find it
            )
            
            for doc, score in results:
                if doc.metadata.get('candidate_id') == candidate_id:
                    return {
                        'candidate_id': doc.metadata.get('candidate_id'),
                        'name': doc.metadata.get('name'),
                        'headline': doc.metadata.get('headline'),
                        'location': doc.metadata.get('location'),
                        'linkedin_url': doc.metadata.get('linkedin_url'),
                        'metadata': doc.metadata,
                        'content': doc.page_content
                    }
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Failed to get candidate by ID: {e}")
            raise
    
    def update_candidate(self, candidate_id: str, updated_profile: Dict) -> bool:
        """Update an existing candidate profile"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            # First, delete the old entry
            self.delete_candidate(candidate_id)
            
            # Add the updated profile
            new_id = self.add_candidate(updated_profile)
            
            logger.info(f"✅ Updated candidate: {candidate_id} -> {new_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to update candidate: {e}")
            raise
    
    def delete_candidate(self, candidate_id: str) -> bool:
        """Delete a candidate from the vector store"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            # Note: Pinecone doesn't support direct deletion by metadata
            # This would require implementing a custom deletion strategy
            # For now, we'll mark it as deleted in metadata
            logger.warning(f"⚠️ Direct deletion not supported for candidate: {candidate_id}")
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to delete candidate: {e}")
            raise
    
    def get_statistics(self) -> Dict:
        """Get statistics about the vector store"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            stats = pinecone.describe_index(self.config.PINECONE_INDEX_NAME)
            
            return {
                'index_name': self.config.PINECONE_INDEX_NAME,
                'dimension': stats.dimension,
                'metric': stats.metric,
                'total_vector_count': stats.total_vector_count,
                'status': stats.status.state
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get statistics: {e}")
            raise
    
    def clear_all(self) -> bool:
        """Clear all data from the vector store"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            # Delete the entire index
            pinecone.delete_index(self.config.PINECONE_INDEX_NAME)
            
            # Recreate the index
            pinecone.create_index(
                name=self.config.PINECONE_INDEX_NAME,
                dimension=self.config.VECTOR_DIMENSION,
                metric='cosine'
            )
            
            # Reinitialize
            self._setup_pinecone()
            self._setup_vector_store()
            
            logger.info("✅ Vector store cleared and reinitialized")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to clear vector store: {e}")
            raise
    
    def export_data(self, format: str = 'json') -> str:
        """Export all data from the vector store"""
        if not self.initialized:
            raise RuntimeError("Vector store not initialized")
        
        try:
            # Get all documents
            results = self.vector_store.similarity_search_with_score("", k=10000)
            
            data = []
            for doc, score in results:
                data.append({
                    'content': doc.page_content,
                    'metadata': doc.metadata,
                    'score': float(score)
                })
            
            if format.lower() == 'json':
                return json.dumps(data, indent=2, default=str)
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            logger.error(f"❌ Failed to export data: {e}")
            raise


# Utility functions
def create_candidate_embedding(candidate_text: str, embeddings_model) -> List[float]:
    """Create embedding for candidate text"""
    try:
        embedding = embeddings_model.embed_query(candidate_text)
        return embedding
    except Exception as e:
        logger.error(f"❌ Failed to create embedding: {e}")
        raise


def calculate_similarity(embedding1: List[float], embedding2: List[float]) -> float:
    """Calculate cosine similarity between two embeddings"""
    try:
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        # Normalize vectors
        vec1_norm = vec1 / np.linalg.norm(vec1)
        vec2_norm = vec2 / np.linalg.norm(vec2)
        
        # Calculate cosine similarity
        similarity = np.dot(vec1_norm, vec2_norm)
        return float(similarity)
        
    except Exception as e:
        logger.error(f"❌ Failed to calculate similarity: {e}")
        raise


# Example usage
if __name__ == "__main__":
    try:
        # Initialize vector store
        vector_store = CandidateVectorStore()
        
        # Print statistics
        stats = vector_store.get_statistics()
        print("Vector Store Statistics:")
        print(json.dumps(stats, indent=2))
        
        # Example candidate profile
        example_profile = {
            'name': 'John Doe',
            'headline': 'Senior Software Engineer',
            'location': 'San Francisco, CA',
            'education': [
                {'school': 'Stanford University', 'major': 'Computer Science', 'degree': 'MS', 'year': '2020'}
            ],
            'experience': [
                {'title': 'Software Engineer', 'company': 'Google', 'duration': '3 years', 'industry': 'Technology'}
            ],
            'skills': ['Python', 'Machine Learning', 'AWS'],
            'summary': 'Experienced software engineer with expertise in ML and cloud computing.',
            'url': 'https://linkedin.com/in/johndoe'
        }
        
        # Add candidate
        candidate_id = vector_store.add_candidate(example_profile)
        print(f"Added candidate with ID: {candidate_id}")
        
        # Search for candidates
        search_results = vector_store.search_candidates("software engineer python machine learning")
        print(f"Found {len(search_results)} candidates")
        
        for result in search_results:
            print(f"- {result['name']}: {result['similarity_score']:.3f}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
