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
 * Displays a loading indicator while workspace info is being fetched
 */
<<<<<<< HEAD
export function LoadingMessage({ message = '加载工作区信息...' }: LoadingMessageProps) {
=======
export function LoadingMessage({ message = 'Loading workspace info...' }: LoadingMessageProps) {
>>>>>>> upstream/develop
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
 * Displays message when no workspace is found for the task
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
<<<<<<< HEAD
        {isPlanReview ? '需要人工审核' : '未找到工作区'}
      </h3>
      <p className="text-sm text-muted-foreground mb-3">
        {isPlanReview
          ? '编码前需要人工审核。请检查 spec.md 是否需要修改。'
          : '未找到此任务的独立工作区。更改可能已直接在项目中完成。'}
=======
        {isPlanReview ? 'Human Review Required' : 'No Workspace Found'}
      </h3>
      <p className="text-sm text-muted-foreground mb-3">
        {isPlanReview
          ? 'Human review required prior to coding. Review your spec.md for any necessary changes.'
          : 'No isolated workspace was found for this task. The changes may have been made directly in your project.'}
>>>>>>> upstream/develop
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
<<<<<<< HEAD
              更新中...
=======
              Updating...
>>>>>>> upstream/develop
            </>
          ) : (
            <>
              <Play className="h-4 w-4 mr-2" />
<<<<<<< HEAD
              开始编码
=======
              Proceed to Coding
>>>>>>> upstream/develop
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
<<<<<<< HEAD
              更新中...
=======
              Updating...
>>>>>>> upstream/develop
            </>
          ) : (
            <>
              <Check className="h-4 w-4 mr-2" />
<<<<<<< HEAD
              标记为完成
=======
              Mark as Done
>>>>>>> upstream/develop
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
 * Displays message when changes have already been staged in the main project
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
        setError(result.error || 'Failed to delete worktree');
        return;
      }

      // Mark task as done - check result since worktree is already deleted
      const statusResult = await persistTaskStatus(task.id, 'done');
      if (!statusResult.success) {
        // Worktree is already deleted but status update failed - inform user of inconsistent state
        setError('Worktree deleted but failed to update task status: ' + (statusResult.error || 'Unknown error'));
        return;
      }

      // Auto-close modal after marking as done
      onClose?.();
    } catch (err) {
      console.error('Error deleting worktree:', err);
      setError(err instanceof Error ? err.message : 'Failed to delete worktree');
    } finally {
      setIsDeleting(false);
    }
  };

  const handleMarkDoneOnly = async () => {
    setIsMarkingDone(true);
    setError(null);

    try {
<<<<<<< HEAD
      await persistTaskStatus(task.id, 'done');
=======
      const result = await persistTaskStatus(task.id, 'done', { keepWorktree: true });
      if (!result.success) {
        setError(result.error || 'Failed to mark as done');
        return;
      }
>>>>>>> upstream/develop
      onClose?.();
    } catch (err) {
      console.error('Error marking task as done:', err);
      setError(err instanceof Error ? err.message : 'Failed to mark as done');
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
        setError(result.error || 'Failed to reset staged state');
        return;
      }

      // Trigger re-render by calling parent callback
      onReviewAgain();
    } catch (err) {
      console.error('Error resetting staged state:', err);
      setError(err instanceof Error ? err.message : 'Failed to reset staged state');
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <div className="rounded-xl border border-success/30 bg-success/10 p-4">
      <h3 className="font-medium text-sm text-foreground mb-2 flex items-center gap-2">
        <GitMerge className="h-4 w-4 text-success" />
<<<<<<< HEAD
        更改已暂存到项目中
      </h3>
      <p className="text-sm text-muted-foreground mb-3">
        此任务的更改已暂存到你的主项目{task.stagedAt ? `（${new Date(task.stagedAt).toLocaleDateString()}）` : ''}。
      </p>
      <div className="bg-background/50 rounded-lg p-3 mb-3">
        <p className="text-xs text-muted-foreground mb-2">后续步骤：</p>
        <ol className="text-xs text-muted-foreground space-y-1 list-decimal list-inside">
          <li>使用 <code className="bg-background px-1 rounded">git status</code> 和 <code className="bg-background px-1 rounded">git diff --staged</code> 查看暂存的更改</li>
          <li>准备好后提交： <code className="bg-background px-1 rounded">git commit -m "你的信息"</code></li>
          <li>满意后推送到远程仓库</li>
=======
        Changes Staged in Project
      </h3>
      <p className="text-sm text-muted-foreground mb-3">
        This task's changes have been staged in your main project{task.stagedAt ? ` on ${new Date(task.stagedAt).toLocaleDateString()}` : ''}.
      </p>
      <div className="bg-background/50 rounded-lg p-3 mb-3">
        <p className="text-xs text-muted-foreground mb-2">Next steps:</p>
        <ol className="text-xs text-muted-foreground space-y-1 list-decimal list-inside">
          <li>Review staged changes with <code className="bg-background px-1 rounded">git status</code> and <code className="bg-background px-1 rounded">git diff --staged</code></li>
          <li>Commit when ready: <code className="bg-background px-1 rounded">git commit -m "your message"</code></li>
          <li>Push to remote when satisfied</li>
>>>>>>> upstream/develop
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
<<<<<<< HEAD
                  清理中...
=======
                  Cleaning up...
>>>>>>> upstream/develop
                </>
              ) : (
                <>
                  <Check className="h-4 w-4 mr-2" />
<<<<<<< HEAD
                  删除工作区并标记完成
=======
                  Delete Worktree & Mark Done
>>>>>>> upstream/develop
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
<<<<<<< HEAD
                  标记中...
=======
                  Marking done...
>>>>>>> upstream/develop
                </>
              ) : (
                <>
                  <Check className="h-4 w-4 mr-2" />
<<<<<<< HEAD
                  标记为完成
=======
                  Mark as Done
>>>>>>> upstream/develop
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
<<<<<<< HEAD
                  标记中...
=======
                  Marking done...
>>>>>>> upstream/develop
                </>
              ) : (
                <>
                  <Check className="h-4 w-4 mr-2" />
<<<<<<< HEAD
                  仅标记完成
=======
                  Mark Done Only
>>>>>>> upstream/develop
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
<<<<<<< HEAD
                  重置中...
=======
                  Resetting...
>>>>>>> upstream/develop
                </>
              ) : (
                <>
                  <RotateCcw className="h-4 w-4 mr-2" />
<<<<<<< HEAD
                  重新审核
=======
                  Review Again
>>>>>>> upstream/develop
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
<<<<<<< HEAD
            "删除工作区并标记完成" 会清理独立工作区。"仅标记完成" 保留工作区供参考。
=======
            "Delete Worktree & Mark Done" cleans up the isolated workspace. "Mark Done Only" keeps it for reference.
>>>>>>> upstream/develop
          </p>
        )}
      </div>
    </div>
  );
}
