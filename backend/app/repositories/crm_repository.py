from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.crm import HCP, Interaction, Task, TaskStatus
from app.schemas.crm import HCPCreate, HCPUpdate, InteractionCreate, InteractionUpdate, TaskCreate, TaskUpdate


def list_hcps(db: Session, query: str | None = None) -> list[HCP]:
    stmt = select(HCP).order_by(HCP.name)
    if query:
        pattern = f"%{query}%"
        stmt = stmt.where(
            HCP.name.ilike(pattern)
            | HCP.specialty.ilike(pattern)
            | HCP.organization.ilike(pattern)
            | HCP.city.ilike(pattern)
        )
    return list(db.scalars(stmt))


def get_hcp(db: Session, hcp_id: str) -> HCP | None:
    stmt = (
        select(HCP)
        .options(selectinload(HCP.interactions), selectinload(HCP.tasks))
        .where(HCP.id == hcp_id)
    )
    return db.scalar(stmt)


def create_hcp(db: Session, payload: HCPCreate) -> HCP:
    hcp = HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


def update_hcp(db: Session, hcp: HCP, payload: HCPUpdate) -> HCP:
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(hcp, key, value)
    db.commit()
    db.refresh(hcp)
    return hcp


def delete_hcp(db: Session, hcp: HCP) -> None:
    db.delete(hcp)
    db.commit()


def create_interaction(db: Session, hcp_id: str, payload: InteractionCreate) -> Interaction:
    interaction = Interaction(hcp_id=hcp_id, **payload.model_dump(mode="json"))
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


def list_interactions(db: Session, hcp_id: str | None = None) -> list[Interaction]:
    stmt = select(Interaction).order_by(Interaction.occurred_on.desc(), Interaction.created_at.desc())
    if hcp_id:
        stmt = stmt.where(Interaction.hcp_id == hcp_id)
    return list(db.scalars(stmt))


def get_interaction(db: Session, interaction_id: str) -> Interaction | None:
    return db.get(Interaction, interaction_id)


def update_interaction(db: Session, interaction: Interaction, payload: InteractionUpdate) -> Interaction:
    for key, value in payload.model_dump(exclude_unset=True, mode="json").items():
        setattr(interaction, key, value)
    db.commit()
    db.refresh(interaction)
    return interaction


def delete_interaction(db: Session, interaction: Interaction) -> None:
    db.delete(interaction)
    db.commit()


def list_tasks(db: Session, status: TaskStatus | None = None) -> list[Task]:
    stmt = select(Task).order_by(Task.due_date)
    if status:
        stmt = stmt.where(Task.status == status.value)
    return list(db.scalars(stmt))


def create_task(db: Session, payload: TaskCreate) -> Task:
    task = Task(**payload.model_dump(mode="json"))
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task_id: str, payload: TaskUpdate) -> Task | None:
    task = db.get(Task, task_id)
    if not task:
        return None
    for key, value in payload.model_dump(exclude_unset=True, mode="json").items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task
