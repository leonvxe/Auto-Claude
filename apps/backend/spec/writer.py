"""
规格编写模块
===================

规格文档创建和验证。
"""

import json
from datetime import datetime
from pathlib import Path


def create_minimal_plan(spec_dir: Path, task_description: str) -> Path:
    """为简单任务创建最小实现计划。"""
    plan = {
        "spec_name": spec_dir.name,
        "workflow_type": "simple",
        "total_phases": 1,
        "recommended_workers": 1,
        "phases": [
            {
                "phase": 1,
                "name": "实现",
                "description": task_description or "简单实现",
                "depends_on": [],
                "subtasks": [
                    {
                        "id": "subtask-1-1",
                        "description": task_description or "实现更改",
                        "service": "main",
                        "status": "pending",
                        "files_to_create": [],
                        "files_to_modify": [],
                        "patterns_from": [],
                        "verification": {
                            "type": "manual",
                            "run": "验证更改按预期工作",
                        },
                    }
                ],
            }
        ],
        "metadata": {
            "created_at": datetime.now().isoformat(),
            "complexity": "simple",
            "estimated_sessions": 1,
        },
    }

    plan_file = spec_dir / "implementation_plan.json"
    with open(plan_file, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)

    return plan_file


def get_plan_stats(spec_dir: Path) -> dict:
    """如果可用，从实现计划获取统计信息。"""
    plan_file = spec_dir / "implementation_plan.json"
    if not plan_file.exists():
        return {}

    try:
        with open(plan_file, encoding="utf-8") as f:
            plan_data = json.load(f)
        total_subtasks = sum(
            len(p.get("subtasks", [])) for p in plan_data.get("phases", [])
        )
        return {
            "total_subtasks": total_subtasks,
            "total_phases": len(plan_data.get("phases", [])),
        }
    except Exception:
        return {}
