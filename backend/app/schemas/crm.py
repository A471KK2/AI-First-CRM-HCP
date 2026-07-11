from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.crm import InteractionType, TaskStatus


class HCPBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    specialty: str = Field(min_length=2, max_length=120)
    organization: str = Field(min_length=2, max_length=160)
    city: str = Field(min_length=2, max_length=80)
    email: EmailStr
    phone: str = Field(min_length=7, max_length=40)
    priority: str = Field(pattern="^(low|medium|high)$")
    notes: str = ""


class HCPCreate(HCPBase):
    pass


class HCPUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    specialty: str | None = Field(default=None, min_length=2, max_length=120)
    organization: str | None = Field(default=None, min_length=2, max_length=160)
    city: str | None = Field(default=None, min_length=2, max_length=80)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=7, max_length=40)
    priority: str | None = Field(default=None, pattern="^(low|medium|high)$")
    notes: str | None = None


class HCPRead(HCPBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class InteractionBase(BaseModel):
    type: InteractionType
    subject: str = Field(min_length=2, max_length=160)
    summary: str = Field(min_length=2)
    occurred_on: date
    occurred_at: str = Field(default="", max_length=20)
    attendees: str = ""
    materials_shared: str = ""
    samples_distributed: str = ""
    sentiment: str = Field(default="neutral", pattern="^(positive|neutral|negative)$")
    outcomes: str = ""
    follow_up_actions: str = ""


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    type: InteractionType | None = None
    subject: str | None = Field(default=None, min_length=2, max_length=160)
    summary: str | None = Field(default=None, min_length=2)
    occurred_on: date | None = None
    occurred_at: str | None = Field(default=None, max_length=20)
    attendees: str | None = None
    materials_shared: str | None = None
    samples_distributed: str | None = None
    sentiment: str | None = Field(default=None, pattern="^(positive|neutral|negative)$")
    outcomes: str | None = None
    follow_up_actions: str | None = None


class InteractionRead(InteractionBase):
    id: str
    hcp_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskBase(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    due_date: date
    status: TaskStatus = TaskStatus.open


class TaskCreate(TaskBase):
    hcp_id: str


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=160)
    due_date: date | None = None
    status: TaskStatus | None = None


class TaskRead(TaskBase):
    id: str
    hcp_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class HCPDetail(HCPRead):
    interactions: list[InteractionRead]
    tasks: list[TaskRead]


class AssistantRequest(BaseModel):
    message: str = Field(min_length=2, max_length=1000)
    hcp_id: str | None = None


class AssistantResponse(BaseModel):
    answer: str
    used_model: str
    mode: str
    context: dict
    state_trace: list[str]
