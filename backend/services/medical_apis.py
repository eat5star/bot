import httpx
import os
from typing import List, Dict, Optional
import asyncio
import json

class MedicalAPIService:
    """Service for querying external medical APIs and databases"""
    
    def __init__(self):
        self.fda_api_key = os.getenv("FDA_API_KEY")
        self.nih_api_key = os.getenv("NIH_API_KEY")
        self.timeout = 10.0
        
        # Trusted medical sources for web search
        self.trusted_domains = [
            "mayoclinic.org",
            "webmd.com",
            "medlineplus.gov",
            "nih.gov",
            "cdc.gov",
            "who.int",
            "healthline.com",
            "drugs.com",
            "rxlist.com"
        ]
    
    async def search_medical_info(self, query: str, patient_age: int) -> List[Dict]:
        """Search multiple medical APIs and databases"""
        results = []
        
        # Run searches concurrently
        tasks = [
            self._search_fda_drugs(query),
            self._search_nih_literature(query),
            self._search_medline_plus(query, patient_age),
        ]
        
        try:
            api_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in api_results:
                if isinstance(result, list):
                    results.extend(result)
                elif isinstance(result, Exception):
                    print(f"API search error: {result}")
            
            # Limit and rank results
            return self._rank_and_filter_results(results, query)[:5]
        
        except Exception as e:
            print(f"Error in medical API search: {e}")
            return []
    
    async def _search_fda_drugs(self, query: str) -> List[Dict]:
        """Search FDA drug database"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Search FDA drug labels
                url = "https://api.fda.gov/drug/label.json"
                params = {
                    "search": f"description:{query} OR indications_and_usage:{query}",
                    "limit": 3
                }
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    results = []
                    
                    for result in data.get("results", []):
                        # Extract relevant information
                        brand_name = result.get("openfda", {}).get("brand_name", ["Unknown"])[0]
                        indications = result.get("indications_and_usage", [""])[0]
                        dosage = result.get("dosage_and_administration", [""])[0]
                        warnings = result.get("warnings", [""])[0]
                        
                        content = f"Drug: {brand_name}\n"
                        if indications:
                            content += f"Indications: {indications[:300]}...\n"
                        if dosage:
                            content += f"Dosage: {dosage[:200]}...\n"
                        if warnings:
                            content += f"Warnings: {warnings[:200]}...\n"
                        
                        results.append({
                            "source": "FDA Drug Database",
                            "content": content,
                            "url": "https://www.fda.gov/drugs",
                            "relevance": self._calculate_relevance(content, query)
                        })
                    
                    return results
        
        except Exception as e:
            print(f"FDA API error: {e}")
        
        return []
    
    async def _search_nih_literature(self, query: str) -> List[Dict]:
        """Search NIH/PubMed literature"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Search PubMed via eUtils API
                search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
                search_params = {
                    "db": "pubmed",
                    "term": f"{query} AND (treatment OR therapy OR remedy)",
                    "retmax": 3,
                    "retmode": "json"
                }
                
                search_response = await client.get(search_url, params=search_params)
                
                if search_response.status_code == 200:
                    search_data = search_response.json()
                    pmids = search_data.get("esearchresult", {}).get("idlist", [])
                    
                    if pmids:
                        # Fetch article summaries
                        summary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
                        summary_params = {
                            "db": "pubmed",
                            "id": ",".join(pmids),
                            "retmode": "json"
                        }
                        
                        summary_response = await client.get(summary_url, params=summary_params)
                        
                        if summary_response.status_code == 200:
                            summary_data = summary_response.json()
                            results = []
                            
                            for pmid in pmids:
                                article = summary_data.get("result", {}).get(pmid, {})
                                title = article.get("title", "")
                                authors = article.get("authors", [])
                                journal = article.get("fulljournalname", "")
                                
                                author_names = [author.get("name", "") for author in authors[:3]]
                                
                                content = f"Study: {title}\n"
                                content += f"Authors: {', '.join(author_names)}\n"
                                content += f"Journal: {journal}\n"
                                
                                results.append({
                                    "source": "NIH/PubMed",
                                    "content": content,
                                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                                    "relevance": self._calculate_relevance(content, query)
                                })
                            
                            return results
        
        except Exception as e:
            print(f"NIH API error: {e}")
        
        return []
    
    async def _search_medline_plus(self, query: str, patient_age: int) -> List[Dict]:
        """Search MedlinePlus for general medical information"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # MedlinePlus Connect API
                url = "https://connect.medlineplus.gov/service"
                params = {
                    "mainSearchCriteria.v.cs": "2.16.840.1.113883.6.103",
                    "mainSearchCriteria.v.c": query,
                    "knowledgeResponseType": "application/json"
                }
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    results = []
                    
                    # Extract relevant information from MedlinePlus response
                    for entry in data.get("feed", {}).get("entry", [])[:3]:
                        title = entry.get("title", {}).get("_value", "")
                        summary = entry.get("summary", {}).get("_value", "")
                        link = entry.get("link", [{}])[0].get("href", "")
                        
                        content = f"Topic: {title}\n"
                        if summary:
                            content += f"Summary: {summary[:400]}...\n"
                        
                        # Add age-specific note
                        if patient_age < 18:
                            content += "\nNote: This is general information. Pediatric care may differ.\n"
                        elif patient_age > 65:
                            content += "\nNote: Senior patients may require modified treatment approaches.\n"
                        
                        results.append({
                            "source": "MedlinePlus",
                            "content": content,
                            "url": link,
                            "relevance": self._calculate_relevance(content, query)
                        })
                    
                    return results
        
        except Exception as e:
            print(f"MedlinePlus API error: {e}")
        
        return []
    
    def _calculate_relevance(self, content: str, query: str) -> float:
        """Calculate relevance score for search results"""
        content_lower = content.lower()
        query_lower = query.lower()
        query_words = query_lower.split()
        
        # Count query word matches
        matches = sum(1 for word in query_words if word in content_lower)
        base_score = matches / len(query_words) if query_words else 0
        
        # Boost for medical terms
        medical_terms = ['treatment', 'therapy', 'medication', 'dosage', 'symptoms']
        medical_boost = sum(0.1 for term in medical_terms if term in content_lower)
        
        # Boost for specific information
        specific_boost = 0
        if any(term in content_lower for term in ['mg', 'ml', 'daily', 'twice', 'three times']):
            specific_boost = 0.2
        
        return min(base_score + medical_boost + specific_boost, 1.0)
    
    def _rank_and_filter_results(self, results: List[Dict], query: str) -> List[Dict]:
        """Rank and filter results by relevance"""
        # Filter out low-relevance results
        filtered_results = [r for r in results if r.get('relevance', 0) > 0.3]
        
        # Sort by relevance
        filtered_results.sort(key=lambda x: x.get('relevance', 0), reverse=True)
        
        return filtered_results
    
    async def get_drug_interactions(self, drug_name: str) -> List[Dict]:
        """Get drug interaction information"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Search for drug interactions in FDA database
                url = "https://api.fda.gov/drug/label.json"
                params = {
                    "search": f"drug_interactions:{drug_name}",
                    "limit": 2
                }
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    interactions = []
                    
                    for result in data.get("results", []):
                        drug_interactions = result.get("drug_interactions", [""])
                        if drug_interactions and drug_interactions[0]:
                            interactions.append({
                                "source": "FDA",
                                "content": drug_interactions[0][:500] + "...",
                                "type": "drug_interaction"
                            })
                    
                    return interactions
        
        except Exception as e:
            print(f"Drug interaction search error: {e}")
        
        return []