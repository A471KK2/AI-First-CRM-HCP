from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.ai.graph import run_assistant_graph
from app.db.session import get_db
from app.models.crm import TaskStatus
from app.repositories import crm_repository as repo
from app.schemas.crm import (
    AssistantRequest,
    AssistantResponse,
    HCPCreate,
    HCPDetail,
    HCPRead,
    HCPUpdate,
    InteractionCreate,
    InteractionRead,
    InteractionUpdate,
    TaskCreate,
    TaskRead,
    TaskUpdate,
)

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/hcps", response_model=list[HCPRead])
def list_hcps(q: str | None = Query(default=None), db: Session = Depends(get_db)):
    return repo.list_hcps(db, q)


@router.post("/hcps", response_model=HCPRead, status_code=201)
def create_hcp(payload: HCPCreate, db: Session = Depends(get_db)):
    return repo.create_hcp(db, payload)


@router.get("/hcps/{hcp_id}", response_model=HCPDetail)
def get_hcp(hcp_id: str, db: Session = Depends(get_db)):
    hcp = repo.get_hcp(db, hcp_id)
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.patch("/hcps/{hcp_id}", response_model=HCPRead)
def update_hcp(hcp_id: str, payload: HCPUpdate, db: Session = Depends(get_db)):
    hcp = repo.get_hcp(db, hcp_id)
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return repo.update_hcp(db, hcp, payload)


@router.delete("/hcps/{hcp_id}", status_code=204)
def delete_hcp(hcp_id: str, db: Session = Depends(get_db)):
    hcp = repo.get_hcp(db, hcp_id)
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    repo.delete_hcp(db, hcp)


@router.post("/hcps/{hcp_id}/interactions", response_model=InteractionRead, status_code=201)
def create_interaction(hcp_id: str, payload: InteractionCreate, db: Session = Depends(get_db)):
    if not repo.get_hcp(db, hcp_id):
        raise HTTPException(status_code=404, detail="HCP not found")
    return repo.create_interaction(db, hcp_id, payload)


@router.get("/interactions", response_model=list[InteractionRead])
def list_interactions(hcp_id: str | None = None, db: Session = Depends(get_db)):
    if hcp_id and not repo.get_hcp(db, hcp_id):
        raise HTTPException(status_code=404, detail="HCP not found")
    return repo.list_interactions(db, hcp_id)


@router.get("/interactions/{interaction_id}", response_model=InteractionRead)
def get_interaction(interaction_id: str, db: Session = Depends(get_db)):
    interaction = repo.get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.patch("/interactions/{interaction_id}", response_model=InteractionRead)
def update_interaction(interaction_id: str, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = repo.get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return repo.update_interaction(db, interaction, payload)


@router.delete("/interactions/{interaction_id}", status_code=204)
def delete_interaction(interaction_id: str, db: Session = Depends(get_db)):
    interaction = repo.get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    repo.delete_interaction(db, interaction)


@router.get("/tasks", response_model=list[TaskRead])
def list_tasks(status: TaskStatus | None = None, db: Session = Depends(get_db)):
    return repo.list_tasks(db, status)


@router.post("/tasks", response_model=TaskRead, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    if not repo.get_hcp(db, payload.hcp_id):
        raise HTTPException(status_code=404, detail="HCP not found")
    return repo.create_task(db, payload)


@router.patch("/tasks/{task_id}", response_model=TaskRead)
def update_task(task_id: str, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = repo.update_task(db, task_id, payload)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/assistant/chat", response_model=AssistantResponse)
def assistant_chat(payload: AssistantRequest, db: Session = Depends(get_db)):
    result = run_assistant_graph(db, payload.message, payload.hcp_id)
    return AssistantResponse(
        answer=result["answer"],
        used_model=result["used_model"],
        mode=result["mode"],
        context=result["context"],
        state_trace=result["state_trace"],
    )
