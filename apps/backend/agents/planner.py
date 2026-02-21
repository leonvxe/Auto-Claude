"""
规划代理模块
====================

处理后续规划会话，为已完成的规格添加新子任务。
"""

import logging
from pathlib import Path

from core.client import create_client
from phase_config import (
    get_fast_mode,
    get_phase_client_thinking_kwargs,
    get_phase_model,
    get_phase_model_betas,
)
from phase_event import ExecutionPhase, emit_phase
from task_logger import (
    LogPhase,
    get_task_logger,
)
from ui import (
    BuildState,
    Icons,
    StatusManager,
    bold,
    box,
    highlight,
    icon,
    muted,
    print_status,
)

from .session import run_agent_session

logger = logging.getLogger(__name__)


async def run_followup_planner(
    project_dir: Path,
    spec_dir: Path,
    model: str,
    verbose: bool = False,
) -> bool:
    """
    运行后续规划器，为已完成的规格添加新子任务。

    这是 run_autonomous_agent 的简化版本：
    1. 创建客户端
    2. 加载后续规划器 prompt
    3. 运行单次规划会话
    4. 在计划更新后返回（不进入编码循环）

    规划代理将：
    - 读取 FOLLOWUP_REQUEST.md 获取新任务
    - 读取现有的 implementation_plan.json
    - 添加带有待处理子任务的新阶段
    - 将计划状态更新回 in_progress

    参数：
        project_dir: 项目根目录
        spec_dir: 包含已完成规格的目录
        model: 要使用的 Claude 模型
        verbose: 是否显示详细输出

    返回：
        bool: 如果规划成功完成则返回 True
    """
    from implementation_plan import ImplementationPlan
    from prompts import get_followup_planner_prompt

    # 为 ccstatusline 初始化状态管理器
    status_manager = StatusManager(project_dir)
    status_manager.set_active(spec_dir.name, BuildState.PLANNING)
    emit_phase(ExecutionPhase.PLANNING, "后续规划")

    # 初始化任务记录器用于持久化日志
    task_logger = get_task_logger(spec_dir)

    # 显示标题
    content = [
        bold(f"{icon(Icons.GEAR)} 后续规划会话"),
        "",
        f"规格：{highlight(spec_dir.name)}",
        muted("向已完成规格添加后续工作。"),
        "",
        muted("代理将读取您的 FOLLOWUP_REQUEST.md 并添加新子任务。"),
    ]
    print()
    print(box(content, width=70, style="heavy"))
    print()

    # 在任务记录器中开始规划阶段
    if task_logger:
        task_logger.start_phase(LogPhase.PLANNING, "开始后续规划...")
        task_logger.set_session(1)

    # 使用阶段特定模型和思考预算创建客户端
    # 当没有 CLI 覆盖时，尊重 task_metadata.json 配置
    planning_model = get_phase_model(spec_dir, "planning", model)
    planning_betas = get_phase_model_betas(spec_dir, "planning", model)
    thinking_kwargs = get_phase_client_thinking_kwargs(spec_dir, "planning", planning_model)
    fast_mode = get_fast_mode(spec_dir)
    logger.info(f"[Planner] [Fast Mode] {'ENABLED' if fast_mode else 'disabled'} for follow-up planning")
    client = create_client(
        project_dir,
        spec_dir,
        planning_model,
        agent_type="planner",
        betas=planning_betas,
        fast_mode=fast_mode,
        **thinking_kwargs,
    )

    # 生成后续规划器 prompt
    prompt = get_followup_planner_prompt(spec_dir)

    print_status("正在运行后续规划器...", "progress")
    print()

    try:
        # 运行单次规划会话
        async with client:
            status, response, error_info = await run_agent_session(
                client, prompt, spec_dir, verbose, phase=LogPhase.PLANNING
            )

        # 在任务记录器中结束规划阶段
        if task_logger:
            task_logger.end_phase(
                LogPhase.PLANNING,
                success=(status != "error"),
                message="后续规划会话已完成",
            )

        if status == "error":
            print()
            print_status("后续规划失败", "error")
            status_manager.update(state=BuildState.ERROR)
            return False

        # 验证计划已更新（应该有待处理的子任务）
        plan_file = spec_dir / "implementation_plan.json"
        if plan_file.exists():
            plan = ImplementationPlan.load(plan_file)

            # 检查是否有待处理的子任务
            all_subtasks = [c for p in plan.phases for c in p.subtasks]
            pending_subtasks = [c for c in all_subtasks if c.status.value == "pending"]

            if pending_subtasks:
                # 将计划状态重置为 in_progress（以防规划器没有这样做）
                plan.reset_for_followup()
                await plan.async_save(plan_file)

                print()
                content = [
                    bold(f"{icon(Icons.SUCCESS)} 后续规划完成"),
                    "",
                    f"新待处理子任务：{highlight(str(len(pending_subtasks)))}",
                    f"总子任务数：{len(all_subtasks)}",
                    "",
                    muted("下一步："),
                    f"  运行：{highlight(f'python auto-claude/run.py --spec {spec_dir.name}')}",
                ]
                print(box(content, width=70, style="heavy"))
                print()
                status_manager.update(state=BuildState.PAUSED)
                return True
            else:
                print()
                print_status("警告：规划后未找到待处理子任务", "warning")
                print(muted("规划器可能未添加新子任务。"))
                print(muted("请手动检查 implementation_plan.json。"))
                status_manager.update(state=BuildState.PAUSED)
                return False
        else:
            print()
            print_status("错误：规划后未找到 implementation_plan.json", "error")
            status_manager.update(state=BuildState.ERROR)
            return False

    except Exception as e:
        print()
        print_status(f"后续规划错误：{e}", "error")
        if task_logger:
            task_logger.log_error(f"后续规划错误：{e}", LogPhase.PLANNING)
        status_manager.update(state=BuildState.ERROR)
        return False
