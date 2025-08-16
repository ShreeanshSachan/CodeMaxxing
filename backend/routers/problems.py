# backend/routers/problems.py
from fastapi import APIRouter, Depends, HTTPException, status,Query
from typing import Annotated,List,Optional
from models import Problem
from dependency import get_current_user_from_token, db # Corrected import


# ... (rest of your problems.py code) ...

router = APIRouter()

@router.post("/admin/problems", status_code=status.HTTP_201_CREATED)
async def create_problem(
    problem_data: Problem, 
    current_user: Annotated[dict, Depends(get_current_user_from_token)]
):
    """
    An admin-only endpoint to upload a new coding problem.
    """
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource."
        )

    problem_ref = db.collection('problems').document(problem_data.id)
    if problem_ref.get().exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Problem with this ID already exists")
    
    problem_ref.set(problem_data.model_dump())

    return {"message": "Problem uploaded successfully.", "problem_id": problem_data.id}

@router.get("/problems")
async def get_problems(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=0),
    difficulty: Optional[List[str]] = Query(None),
    topics: Optional[List[str]] = Query(None)
):
    """
    Retrieves a list of problems with pagination and multiple filters.
    """
    problems_ref = db.collection('problems')
    query = problems_ref.order_by('id')

    # Apply filters if provided
    if difficulty:
        # Filter by multiple difficulty levels using 'where_in'
        query = query.where('difficulty', 'in', difficulty)
    if topics:
        # Filter by multiple topics using 'array_contains_any'
        query = query.where('topics', 'array_contains_any', topics)

    # Apply pagination
    query = query.limit(limit).offset(skip)
    
    docs = query.stream()
    problems = [doc.to_dict() for doc in docs]

    return problems

@router.post("/admin/problems/bulk", status_code=status.HTTP_201_CREATED)
async def create_problems_bulk(
    problems_list: List[Problem],
    current_user: Annotated[dict, Depends(get_current_user_from_token)]
):
    """
    An admin-only endpoint to upload a list of coding problems.
    """
    # Authorization check
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource."
        )

    uploaded_count = 0
    for problem_data in problems_list:
        problem_ref = db.collection('problems').document(problem_data.id)
        
        # Check if problem already exists to avoid overwriting
        if not problem_ref.get().exists:
            problem_ref.set(problem_data.model_dump())
            uploaded_count += 1
    
    return {
        "message": f"Successfully uploaded {uploaded_count} new problems.", 
        "total_problems_in_list": len(problems_list)
    }