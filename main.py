from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any



from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Domain-Driven Memory Fabric API")




app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or restrict to ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# -------------------------------------------------------------------
# Domain Configs (Ensure this matches your actual config structure)
# -------------------------------------------------------------------

DOMAIN_CONFIGS = {
    "care": {
        "name": "Customer Care",
        "vocabulary": ["customer", "complaint", "resolve", "ticket", "support", "issue"],
        "policy": {"retention_days": 30, "confidentiality": "high"},
    },
    "sales": {
        "name": "Sales & Deals",
        "vocabulary": ["lead", "deal", "discount", "proposal", "quote", "close"],
        "policy": {"retention_days": 60, "confidentiality": "medium"},
    },
}

# -------------------------------------------------------------------
# Storage (temporary in-memory for demonstration)
# Replace with DB / Vector DB in your actual logic
# -------------------------------------------------------------------

MEMORY_STORE = {
    "care": [
        {"agent_id": "agent-01", "content": "Resolved customer billing issue"},
        {"agent_id": "agent-02", "content": "Handled product return dispute"},
    ],
    "sales": [
        {"agent_id": "agent-01", "content": "Followed up with enterprise lead"},
        {"agent_id": "agent-03", "content": "Closed deal with renewal discount applied"},
    ],
}

# -------------------------------------------------------------------
# Helper: Detect Domain
# -------------------------------------------------------------------

def detect_domain(query_text: str) -> Optional[str]:
    text = query_text.lower()
    scores = {}

    for domain_id, config in DOMAIN_CONFIGS.items():
        score = sum(text.count(word.lower()) for word in config["vocabulary"])
        if score > 0:
            scores[domain_id] = score

    if not scores:
        return None

    return max(scores, key=scores.get)

# -------------------------------------------------------------------
# Model for Auto Query Input
# -------------------------------------------------------------------

class AutoMemoryQuery(BaseModel):
    query_text: str
    agent_id: str
    limit: int = 10

# -------------------------------------------------------------------
# NEW ENDPOINT
# -------------------------------------------------------------------

@app.post("/memory/auto-query")
def auto_query_memory(request: AutoMemoryQuery):
    domain = detect_domain(request.query_text)
    if not domain:
        raise HTTPException(status_code=404, detail="No matching domain found")

    # Retrieve stored memory for that domain & agent
    results = [
        mem for mem in MEMORY_STORE.get(domain, [])
        if mem["agent_id"] == request.agent_id
    ]

    # Truncate results if limit specified
    results = results[: request.limit]

    return {
        "detected_domain": domain,
        "domain_name": DOMAIN_CONFIGS[domain]["name"],
        "policy": DOMAIN_CONFIGS[domain]["policy"],
        "results": results,
        "result_count": len(results)
    }
