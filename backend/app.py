from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import re
import json

from config import config
from utils.db_helper import db_helper

# LangChain imports
from utils.gemini_client import GeminiClient

# Simple message helpers compatible with GeminiClient.invoke
def SystemMessage(content: str) -> dict:
    return {"role": "system", "content": content}

def HumanMessage(content: str) -> dict:
    return {"role": "user", "content": content}

app = FastAPI(title="NetSuite Audit Assistant API")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini client
llm = GeminiClient(api_key=config.GEMINI_API_KEY, model=config.GEMINI_MODEL)

# Request Models
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    results: List[Dict[str, Any]]
    summary: str
    anomalies: Optional[List[Dict[str, Any]]] = None
    query_interpretation: str

# NLP to Query Conversion
def convert_nl_to_query(natural_language: str) -> Dict[str, Any]:
    """Convert natural language to database query parameters"""
    
    system_prompt = """You are an expert at converting natural language queries into structured database queries for a NetSuite audit system.

The database contains audit log records with these fields:
- recordType: "Invoice", "Journal Entry", "Vendor Bill", "Purchase Order"
- recordId: unique identifier
- field: "Amount", "Status", "DueDate", "CustomerName"
- oldValue: previous value (numeric for Amount, string for others)
- newValue: new value (numeric for Amount, string for others)
- createdBy: user name who made the change
- context: "USER_INTERFACE", "WEB_SERVICE", "SCRIPT"
- createdDate: timestamp in format "YYYY-MM-DD HH:MM:SS"
- ipAddress: IP address

Based on the user's query, extract:
1. record_type: which type of record (Invoice, Journal Entry, etc.) or null for all
2. time_period: number of days to look back (e.g., 90 for quarter, 30 for month, 7 for week)
3. status_filter: if asking about pending/approved status
4. amount_range: min and max amounts if specified
5. action: "summary", "anomalies", "list", or "search"

Return ONLY a valid JSON object with these keys. Example:
{"record_type": "Invoice", "time_period": 90, "status_filter": "pending", "action": "list"}"""

    user_prompt = f"Convert this query to structured parameters: {natural_language}"
    
    try:
        response = llm.invoke([
            SystemMessage(system_prompt),
            HumanMessage(user_prompt)
        ], temperature=0)

        # Parse the response
        content = getattr(response, 'content', '')
        if hasattr(content, 'strip'):
            content = content.strip()
        
        # Extract JSON from markdown code blocks if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        query_params = json.loads(content)
        return query_params
    
    except Exception as e:
        print(f"Error in NL conversion: {e}")
        # Default fallback
        return {
            "record_type": None,
            "time_period": 90,
            "status_filter": None,
            "action": "list"
        }

def generate_summary(records: List[Dict[str, Any]], query: str) -> str:
    """Generate a natural language summary of the results"""
    
    if not records:
        return "No records found matching your criteria."
    
    # Calculate key metrics
    record_types = _get_distribution(records, 'recordType')
    fields_changed = _get_distribution(records, 'field')
    users = _get_distribution(records, 'createdBy')
    
    # Find amount changes if relevant
    amount_changes = []
    for r in records:
        if r.get("field") == "Amount":
            try:
                old_val = float(r.get("oldValue", 0))
                new_val = float(r.get("newValue", 0))
                if old_val > 0:
                    change = abs(new_val - old_val)
                    amount_changes.append(change)
            except (ValueError, TypeError):
                continue
    
    system_prompt = """You are a NetSuite audit analysis assistant. Create a clear, professional summary of audit data.
Focus on the most relevant insights based on the user's query. Include:
- Record counts and types found
- Notable changes in amounts or status
- Key users or departments involved
- Any patterns or anomalies worth highlighting
Be specific with numbers but keep the summary under 4 sentences."""

    user_prompt = f"""Summarize these audit results for the query: "{query}"

Data metrics:
- Total records: {len(records)}
- Record types: {json.dumps(record_types)}
- Fields modified: {json.dumps(fields_changed)}
- Unique users: {len(users)}
- Amount changes: {len(amount_changes)} (avg: ${round(sum(amount_changes)/len(amount_changes), 2) if amount_changes else 0})

Sample record: {json.dumps(records[0], indent=2) if records else "None"}"""

    try:
        response = llm.invoke([
            SystemMessage(system_prompt),
            HumanMessage(user_prompt)
        ], temperature=0)
        return getattr(response, 'content', '')
    except Exception as e:
        return f"Found {len(records)} records. Summary generation unavailable."

def _get_distribution(records: List[Dict], key: str) -> Dict[str, int]:
    """Helper to get distribution of values"""
    dist = {}
    for r in records:
        val = r.get(key, "Unknown")
        dist[val] = dist.get(val, 0) + 1
    return dist

def _is_anomaly(record: Dict[str, Any]) -> bool:
    """Check if a record shows anomalous behavior"""
    try:
        if record.get("field") == "Amount":
            old_val = float(record.get("oldValue", 0))
            new_val = float(record.get("newValue", 0))
            if old_val > 0:
                change_percent = abs((new_val - old_val) / old_val) * 100
                return change_percent > 50
        elif record.get("field") == "Status":
            # Status changes outside business hours or multiple in short time
            created = datetime.strptime(record["createdDate"], "%Y-%m-%d %H:%M:%S")
            is_business_hours = 9 <= created.hour <= 17
            return not is_business_hours
        return False
    except (ValueError, TypeError, KeyError):
        return False

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "NetSuite Audit Assistant API",
        "version": "1.0",
        "endpoints": ["/query", "/summary", "/anomalies", "/health"]
    }

@app.get("/health")
async def health_check():
    try:
        stats = db_helper.get_summary_stats()
        return {
            "status": "healthy",
            "database": "connected",
            "total_records": stats["total_records"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process natural language query and return results"""
    
    try:
        # Convert NL to query parameters
        query_params = convert_nl_to_query(request.query)
        
        # Build combined query
        action = query_params.get("action", "list")
        time_period = query_params.get("time_period", 90)
        record_type = query_params.get("record_type")
        status_filter = query_params.get("status_filter")
        
        # Start with date range as base query
        end_date = datetime.now()
        start_date = end_date - timedelta(days=time_period)
        
        query = {
            "createdDate": {
                "$gte": start_date.strftime("%Y-%m-%d %H:%M:%S"),
                "$lte": end_date.strftime("%Y-%m-%d 23:59:59")
            }
        }
        
        # Add record type filter if specified
        if record_type:
            query["recordType"] = {"$regex": record_type, "$options": "i"}
            
        # Add status filter if specified
        if status_filter:
            # Get records where Status field was changed to the specified status
            status_records = db_helper.query_by_status(status_filter)
            record_ids = [r["recordId"] for r in status_records]
            if record_ids:
                query["recordId"] = {"$in": record_ids}
        
        # Execute query with combined filters
        if action == "anomalies":
            # For anomalies, first get filtered records then detect anomalies
            base_records = db_helper.execute_custom_query(query, limit=200)
            results = [r for r in base_records if _is_anomaly(r)]
            anomalies = results
        else:
            results = db_helper.execute_custom_query(query, limit=100)
            # Get anomalies only for the current result set
            anomalies = [r for r in results if _is_anomaly(r)][:10] if results else None
        
        # Generate summary
        summary = generate_summary(results, request.query)
        
        return QueryResponse(
            results=results[:50],  # Limit results sent to frontend
            summary=summary,
            anomalies=anomalies[:10] if anomalies else None,
            query_interpretation=json.dumps(query_params, indent=2)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

@app.get("/summary")
async def get_summary():
    """Get overall summary statistics"""
    try:
        stats = db_helper.get_summary_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get summary: {str(e)}")

@app.get("/anomalies")
async def get_anomalies(limit: int = 20):
    """Get detected anomalies"""
    try:
        anomalies = db_helper.detect_anomalies(limit=limit)
        return {
            "count": len(anomalies),
            "anomalies": anomalies
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get anomalies: {str(e)}")

@app.get("/records/{record_type}")
async def get_records_by_type(record_type: str, limit: int = 50):
    """Get records by type"""
    try:
        records = db_helper.query_by_record_type(record_type, limit=limit)
        return {
            "count": len(records),
            "records": records
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get records: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.API_HOST, port=config.API_PORT)