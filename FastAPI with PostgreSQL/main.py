"""
TP1 - FastAPI Tutorial (Wahid Hamdi)
To-Do List Application demonstrating:
- GET and POST Routes
- HTTP Error Handling
- JSON Request and Path Parameters
- Pydantic Models
- Response Models
- Interactive Documentation
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional

# Create app instance
app = FastAPI(
    title="To-Do List API",
    description="A simple To-Do List application built with FastAPI",
    version="1.0.0"
)

# In-memory database (list of items)
items: List = []


# ============ PYDANTIC MODELS ============
class Item(BaseModel):
    """Item model with validation"""
    text: str = Field(..., min_length=1, description="Task description")  # Required field (no default)
    is_done: bool = Field(default=False, description="Task completion status")


class ItemResponse(Item):
    """Response model for items"""
    id: int
    class Config:
        from_attributes = True


# ============ ROOT ENDPOINT ============
@app.get("/")
def root():
    """Root endpoint - welcome message"""
    return {
        "message": "Welcome to To-Do List API",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "POST /items": "Create a new item",
            "GET /items": "List all items (with limit)",
            "GET /items/{item_id}": "Get a specific item by ID"
        }
    }


# ============ POST ROUTE - Create Item ============
@app.post("/items", response_model=Item, status_code=201)
def create_item(item: Item):
    """
    Create a new to-do item.
    
    - **text**: Task description (required)
    - **is_done**: Completion status (default: false)
    """
    items.append(item)
    # Return the last item (the one we just added)
    return item


# ============ GET ROUTE - List Items with Query Parameter ============
@app.get("/items", response_model=List[Item])
def list_items(limit: int = Query(default=10, ge=1, le=100, description="Number of items to return")):
    """
    List all to-do items.
    
    - **limit**: Number of items to return (default: 10, max: 100)
    """
    return items[0:limit]


# ============ GET ROUTE - Get Single Item with Path Parameter ============
@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    """
    Get a specific to-do item by its ID.
    
    - **item_id**: Index of the item in the list (0-based)
    """
    # Check if item_id is valid
    if item_id < 0 or item_id >= len(items):
        raise HTTPException(
            status_code=404, 
            detail=f"Item {item_id} not found. Total items: {len(items)}"
        )
    return items[item_id]


# ============ DELETE ROUTE - Remove Item (Extra feature) ============
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    """Delete a to-do item by its ID."""
    if item_id < 0 or item_id >= len(items):
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} not found"
        )
    deleted_item = items.pop(item_id)
    return {"message": f"Item '{deleted_item.text}' deleted successfully"}


# ============ PUT ROUTE - Update Item (Extra feature) ============
@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, item: Item):
    """Update an existing to-do item."""
    if item_id < 0 or item_id >= len(items):
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} not found"
        )
    items[item_id] = item
    return item


# ============ FASTAPI VS FLASK VS DJANGO COMPARISON ============
@app.get("/comparison/fastapi-vs-flask-vs-django")
def framework_comparison():
    """Compare FastAPI with Flask and Django"""
    return {
        "FastAPI": {
            "async": "✅ Yes (by default)",
            "speed": "⚡ Very High",
            "learning_curve": "📈 Easy",
            "documentation": "📚 Auto-generated (Swagger/ReDoc)",
            "data_validation": "✅ Pydantic built-in",
            "use_case": "APIs, microservices"
        },
        "Flask": {
            "async": "🟡 Optional (needs extra)",
            "speed": "⚡ Medium",
            "learning_curve": "📈 Easy",
            "documentation": "📝 Manual",
            "data_validation": "❌ Need extensions",
            "use_case": "Small to medium apps"
        },
        "Django": {
            "async": "🟡 Partial (newer versions)",
            "speed": "⚡ Medium",
            "learning_curve": "📈 Steep",
            "documentation": "📚 Excellent",
            "data_validation": "✅ Forms/DRF",
            "use_case": "Large, full-featured apps"
        },
        "conclusion": "FastAPI is best for modern APIs due to async support, auto-docs, and Pydantic integration!"
    }


# ============ DEMO ERROR HANDLING ============
@app.get("/demo/error-handling")
def demo_error_handling():
    """Demonstrate how FastAPI handles errors"""
    return {
        "message": "FastAPI makes error handling easy!",
        "example": {
            "404_error": "GET /items/999 → HTTPException(404, 'Item not found')",
            "validation_error": "POST /items with missing 'text' → ValidationError"
        },
        "benefit": "No more Internal Server Errors! Clear, meaningful error messages."
    }


# ============ WHY USE FASTAPI? ============
@app.get("/why-fastapi")
def why_fastapi():
    """Explain why FastAPI is great"""
    return {
        "reasons": [
            "✅ Easy to learn - intuitive syntax",
            "✅ Fast development - write less code",
            "✅ High performance - async by default (on par with NodeJS/Go)",
            "✅ Automatic interactive documentation - /docs and /redoc",
            "✅ Built-in data validation - Pydantic integration",
            "✅ Type hints support - better IDE experience",
            "✅ Modern Python - supports async/await"
        ],
        "statistics": {
            "performance": "Top 3 fastest Python frameworks",
            "github_stars": "70k+",
            "adopted_by": "Netflix, Uber, Microsoft"
        }
    }