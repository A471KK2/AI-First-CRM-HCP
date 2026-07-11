import logging

from sqlalchemy.orm import Session

from app.repositories.crm_repository import get_hcp, list_hcps, list_tasks

logger = logging.getLogger(__name__)


def get_hcp_context(db: Session, hcp_id: str | None) -> dict:
    logger.info("ai_tool.get_hcp_context.start hcp_id=%s", hcp_id or "global")
    if hcp_id:
        hcp = get_hcp(db, hcp_id)
        if not hcp:
            logger.warning("ai_tool.get_hcp_context.not_found hcp_id=%s", hcp_id)
            return {"error": "HCP not found"}
        context = {
            "hcp": {
                "id": hcp.id,
                "name": hcp.name,
                "specialty": hcp.specialty,
                "organization": hcp.organization,
                "city": hcp.city,
                "priority": hcp.priority,
                "notes": hcp.notes,
            },
            "interactions": [
                {
                    "type": item.type,
                    "subject": item.subject,
                    "summary": item.summary,
                    "occurred_on": item.occurred_on.isoformat(),
                    "occurred_at": item.occurred_at,
                    "attendees": item.attendees,
                    "materials_shared": item.materials_shared,
                    "samples_distributed": item.samples_distributed,
                    "sentiment": item.sentiment,
                    "outcomes": item.outcomes,
                    "follow_up_actions": item.follow_up_actions,
                }
                for item in sorted(hcp.interactions, key=lambda row: row.occurred_on, reverse=True)
            ],
            "tasks": [
                {
                    "title": item.title,
                    "due_date": item.due_date.isoformat(),
                    "status": item.status,
                }
                for item in sorted(hcp.tasks, key=lambda row: row.due_date)
            ],
        }
        logger.info(
            "ai_tool.get_hcp_context.complete hcp_id=%s interactions=%s tasks=%s",
            hcp_id,
            len(context["interactions"]),
            len(context["tasks"]),
        )
        return context

    context = {
        "hcps": [
            {
                "id": hcp.id,
                "name": hcp.name,
                "specialty": hcp.specialty,
                "organization": hcp.organization,
                "city": hcp.city,
                "priority": hcp.priority,
            }
            for hcp in list_hcps(db)
        ],
        "open_tasks": [
            {
                "id": task.id,
                "hcp_id": task.hcp_id,
                "title": task.title,
                "due_date": task.due_date.isoformat(),
                "status": task.status,
            }
            for task in list_tasks(db)
            if task.status == "open"
        ],
    }
    logger.info(
        "ai_tool.get_hcp_context.complete hcp_id=global hcps=%s open_tasks=%s",
        len(context["hcps"]),
        len(context["open_tasks"]),
    )
    return context
