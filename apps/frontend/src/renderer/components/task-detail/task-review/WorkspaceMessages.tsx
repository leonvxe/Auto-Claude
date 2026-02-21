import { AlertCircle, GitMerge, Loader2, Check, RotateCcw, Play } from 'lucide-react';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../../ui/button';
import { persistTaskStatus, startTaskOrQueue } from '../../../stores/task-store';
import type { Task } from '../../../../shared/types';

interface LoadingMessageProps {
  message?: string;
}

/**
 * 显示加载指示器，正在获取工作区信息
 */
export function LoadingMessage({ message = '正在加载工作区信息...' }: LoadingMessageProps) {
  return (
    <div className="rounded-xl border border-border bg-secondary/30 p-4">
      <div className="flex items-center gap-2 text-muted-foreground">
        <Loader2 className="h-4 w-4 animate-spin" />
        <span className="text-sm">{message}</span>
      </div>
    </div>
  );
}

interface NoWorkspaceMessageProps {
  task?: Task;
  onClose?: () => void;
}

/**
 * 当任务没有找到工作区时显示消息
 */
export function NoWorkspaceMessage({ task, onClose }: NoWorkspaceMessageProps) {
  const { t } = useTranslation(['tasks']);
  const [isMarkingDone, setIsMarkingDone] = useState(false);
  const [isProceeding, setIsProceeding] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const isPlanReview =
    task?.status === 'human_review' &&
    task.reviewReason === 'plan_review';

  const handleMarkDone = async () => {
    if (!task) return;

    setIsMarkingDone(true);
    try {
      await persistTaskStatus(task.id, 'done');
      // Auto-close modal after marking as done
      onClose?.();
    } catch (err) {
      console.error('Error marking task as done:', err);
    } finally {
      setIsMarkingDone(false);
    }
  };

  const handleProceedToCoding = async () => {
    if (!task) return;

    setIsProceeding(true);
    setError(null);
    setNotice(null);
    try {
      const result = await startTaskOrQueue(task.id);
      if (!result.success) {
        setError(result.error || t('tasks:wizard.errors.startFailed'));
      } else if (result.action === 'queued') {
        setNotice(t('tasks:queue.movedToQueue'));
      }
    } catch (err) {
      console.error('Error proceeding to coding:', err);
      setError(err instanceof Error ? err.message : 'Failed to start task');
    } finally {
      setIsProceeding(false);
    }
  };

  return (
    <div className="rounded-xl border border-border bg-secondary/30 p-4">
      <h3 className="font-medium text-sm text-foreground mb-2 flex items-center gap-2">
        <AlertCircle className="h-4 w-4 text-muted-foreground" />
        {isPlanReview ? '需要人工审核' : '未找到工作区'}
      </h3>
      <p className="text-sm text-muted-foreground mb-3">
        {isPlanReview
          ? '编码前需要人工审核。请查看你的 spec.md 进行必要的更改。'
          : '未找到此任务的隔离工作区。更改可能已直接在你的项目中完成。'}
      </p>

      {/* Allow marking as done */}
      {isPlanReview ? (
        <Button
          onClick={handleProceedToCoding}
          disabled={isProceeding}
          size="sm"
          variant="default"
          className="w-full"
        >
          {isProceeding ? (
            <>
              <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              更新中...
            </>
          ) : (
            <>
              <Play className="h-4 w-4 mr-2" />
              开始编码
            </>
          )}
        </Button>
      ) : task && task.status === 'human_review' && (
        <Button
          onClick={handleMarkDone}
          disabled={isMarkingDone}
          size="sm"
          variant="default"
          className="w-full"
        >
          {isMarkingDone ? (
            <>
              <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              更新中...
            </>
          ) : (
            <>
              <Check className="h-4 w-4 mr-2" />
              标记为完成
            </>
          )}
        </Button>
      )}

      {error && (
        <p className="text-xs text-destructive mt-2">{error}</p>
      )}
      {notice && (
        <p className="text-xs text-muted-foreground mt-2">{notice}</p>
      )}
    </div>
  );
}

interface StagedInProjectMessageProps {
  task: Task;
  projectPath?: string;
  hasWorktree?: boolean;
  onClose?: () => void;
  onReviewAgain?: () => void;
}

/**
 * 当更改已在主项目暂存时显示消息
 */
export function StagedInProjectMessage({ task, projectPath, hasWorktree = false, onClose, onReviewAgain }: StagedInProjectMessageProps) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [isMarkingDone, setIsMarkingDone] = useState(false);
  const [isResetting, setIsResetting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleDeleteWorktreeAndMarkDone = async () => {
    setIsDeleting(true);
    setError(null);

    try {
      // Call the discard/delete worktree command
      // Pass skipStatusChange=true to prevent backend from resetting to 'backlog'
      // since we explicitly set status to 'done' immediately after
      const result = await window.electronAPI.discardWorktree(task.id, true);

      if (!result.success) {
        setError(result.error || '删除工作区失败');
        return;
      }

      // Mark task as done - check result since worktree is already deleted
      const statusResult = await persistTaskStatus(task.id, 'done');
      if (!statusResult.success) {
        // Worktree is already deleted but status update failed - inform user of inconsistent state
        setError('工作区已删除但任务状态更新失败：' + (statusResult.error || '未知错误'));
        return;
      }

      // Auto-close modal after marking as done
      onClose?.();
    } catch (err) {
      console.error('Error deleting worktree:', err);
      setError(err instanceof Error ? err.message : '删除工作区失败');
    } finally {
      setIsDeleting(false);
    }
  };

  const handleMarkDoneOnly = async () => {
    setIsMarkingDone(true);
    setError(null);

    try {
      const result = await persistTaskStatus(task.id, 'done', { keepWorktree: true });
      if (!result.success) {
        setError(result.error || '标记为完成失败');
        return;
      }
      onClose?.();
    } catch (err) {
      console.error('Error marking task as done:', err);
      setError(err instanceof Error ? err.message : '标记为完成失败');
    } finally {
      setIsMarkingDone(false);
    }
  };

  const handleReviewAgain = async () => {
    if (!onReviewAgain) return;

    setIsResetting(true);
    setError(null);

    try {
      // Clear the staged flag via IPC
      const result = await window.electronAPI.clearStagedState(task.id);

      if (!result.success) {
        setError(result.error || '重置暂存状态失败');
        return;
      }

      // Trigger re-render by calling parent callback
      onReviewAgain();
    } catch (err) {
      console.error('Error resetting staged state:', err);
      setError(err instanceof Error ? err.message : '重置暂存状态失败');
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <div className="rounded-xl border border-success/30 bg-success/10 p-4">
      <h3 className="font-medium text-sm text-foreground mb-2 flex items-center gap-2">
        <GitMerge className="h-4 w-4 text-success" />
        更改已在项目中暂存
      </h3>
      <p className="text-sm text-muted-foreground mb-3">
        此任务的更改已在你的主项目中暂存{task.stagedAt ? `，时间：${new Date(task.stagedAt).toLocaleDateString()}` : ''}。
      </p>
      <div className="bg-background/50 rounded-lg p-3 mb-3">
        <p className="text-xs text-muted-foreground mb-2">后续步骤：</p>
        <ol className="text-xs text-muted-foreground space-y-1 list-decimal list-inside">
          <li>使用 <code className="bg-background px-1 rounded">git status</code> 和 <code className="bg-background px-1 rounded">git diff --staged</code> 查看暂存的更改</li>
          <li>准备好后提交：<code className="bg-background px-1 rounded">git commit -m "你的提交信息"</code></li>
          <li>满意后推送到远程仓库</li>
        </ol>
      </div>

      {/* Action buttons */}
      <div className="flex flex-col gap-2">
        <div className="flex gap-2">
          {/* Primary action: Mark Done or Delete Worktree & Mark Done */}
          {hasWorktree ? (
            <Button
              onClick={handleDeleteWorktreeAndMarkDone}
              disabled={isDeleting || isMarkingDone || isResetting}
              size="sm"
              variant="default"
              className="flex-1"
            >
              {isDeleting ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  清理中...
                </>
              ) : (
                <>
                  <Check className="h-4 w-4 mr-2" />
                  删除工作区并标记完成
                </>
              )}
            </Button>
          ) : (
            <Button
              onClick={handleMarkDoneOnly}
              disabled={isDeleting || isMarkingDone || isResetting}
              size="sm"
              variant="default"
              className="flex-1"
            >
              {isMarkingDone ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  标记中...
                </>
              ) : (
                <>
                  <Check className="h-4 w-4 mr-2" />
                  标记为完成
                </>
              )}
            </Button>
          )}
        </div>

        {/* Secondary actions row */}
        <div className="flex gap-2">
          {/* Mark Done Only (when worktree exists) - allows keeping worktree */}
          {hasWorktree && (
            <Button
              onClick={handleMarkDoneOnly}
              disabled={isDeleting || isMarkingDone || isResetting}
              size="sm"
              variant="outline"
              className="flex-1"
            >
              {isMarkingDone ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  标记中...
                </>
              ) : (
                <>
                  <Check className="h-4 w-4 mr-2" />
                  仅标记完成
                </>
              )}
            </Button>
          )}

          {/* Review Again button - only show if worktree exists and callback provided */}
          {hasWorktree && onReviewAgain && (
            <Button
              onClick={handleReviewAgain}
              disabled={isDeleting || isMarkingDone || isResetting}
              size="sm"
              variant="outline"
              className="flex-1"
            >
              {isResetting ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  重置中...
                </>
              ) : (
                <>
                  <RotateCcw className="h-4 w-4 mr-2" />
                  重新审核
                </>
              )}
            </Button>
          )}
        </div>

        {error && (
          <p className="text-xs text-destructive">{error}</p>
        )}

        {hasWorktree && (
          <p className="text-xs text-muted-foreground">
            "删除工作区并标记完成"会清理隔离的工作区。"仅标记完成"会保留它供参考。
          </p>
        )}
      </div>
    </div>
  );
}
