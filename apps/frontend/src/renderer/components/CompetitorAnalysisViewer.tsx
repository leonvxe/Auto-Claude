<<<<<<< HEAD
import { useTranslation } from 'react-i18next';
import { TrendingUp, ExternalLink, AlertCircle } from 'lucide-react';
=======
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { TrendingUp, ExternalLink, AlertCircle, Plus } from 'lucide-react';
>>>>>>> upstream/develop
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from './ui/dialog';
import { Badge } from './ui/badge';
<<<<<<< HEAD
import { ScrollArea } from './ui/scroll-area';
=======
import { Button } from './ui/button';
import { ScrollArea } from './ui/scroll-area';
import { AddCompetitorDialog } from './AddCompetitorDialog';
>>>>>>> upstream/develop
import type { CompetitorAnalysis } from '../../shared/types';

interface CompetitorAnalysisViewerProps {
  analysis: CompetitorAnalysis | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
<<<<<<< HEAD
=======
  projectId: string;
>>>>>>> upstream/develop
}

export function CompetitorAnalysisViewer({
  analysis,
  open,
  onOpenChange,
<<<<<<< HEAD
}: CompetitorAnalysisViewerProps) {
  const { t } = useTranslation('common');
=======
  projectId,
}: CompetitorAnalysisViewerProps) {
  const { t } = useTranslation('common');
  const [showAddDialog, setShowAddDialog] = useState(false);
>>>>>>> upstream/develop

  if (!analysis) return null;

  return (
<<<<<<< HEAD
=======
    <>
>>>>>>> upstream/develop
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[85vh] flex flex-col">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-primary" />
<<<<<<< HEAD
            竞品分析结果
          </DialogTitle>
          <DialogDescription>
            已分析 {analysis.competitors.length} 个竞品，识别市场空白与机会
          </DialogDescription>
=======
            {t('competitorAnalysis.analysisResults')}
          </DialogTitle>
          <DialogDescription>
            {t('competitorAnalysis.analysisDescription', { count: analysis.competitors.length })}
          </DialogDescription>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowAddDialog(true)}
            className="mt-2 self-start"
          >
            <Plus className="h-4 w-4 mr-1" />
            {t('competitorAnalysis.addCompetitor')}
          </Button>
>>>>>>> upstream/develop
        </DialogHeader>

        <ScrollArea className="flex-1 overflow-auto pr-4" style={{ maxHeight: 'calc(85vh - 120px)' }}>
          <div className="space-y-6 pb-4">
            {analysis.competitors.map((competitor) => (
              <div
                key={competitor.id}
                className="rounded-lg border border-border p-4 space-y-3"
              >
                {/* Competitor Header */}
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <h3 className="text-lg font-semibold">{competitor.name}</h3>
<<<<<<< HEAD
=======
                      {competitor.source === 'manual' && (
                        <Badge variant="outline" className="text-xs">
                          {t('competitorAnalysis.manualBadge')}
                        </Badge>
                      )}
>>>>>>> upstream/develop
                      {competitor.marketPosition && (
                        <Badge variant="secondary" className="text-xs">
                          {competitor.marketPosition}
                        </Badge>
                      )}
                    </div>
                    {competitor.description && (
                      <p className="text-sm text-muted-foreground">
                        {competitor.description}
                      </p>
                    )}
                  </div>
                  {competitor.url && (
                    <a
                      href={competitor.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary hover:underline flex items-center gap-1 text-sm ml-4"
                      aria-label={t('accessibility.visitExternalLink', { name: competitor.name })}
                    >
                      <ExternalLink className="h-3 w-3" aria-hidden="true" />
<<<<<<< HEAD
                      访问
=======
                      {t('competitorAnalysis.visit')}
>>>>>>> upstream/develop
                      <span className="sr-only">({t('accessibility.opensInNewWindow')})</span>
                    </a>
                  )}
                </div>

                {/* Pain Points */}
                <div>
                  <h4 className="text-sm font-medium mb-2 flex items-center gap-2">
                    <AlertCircle className="h-4 w-4 text-warning" />
<<<<<<< HEAD
                    识别的痛点 ({competitor.painPoints.length})
=======
                    {t('competitorAnalysis.identifiedPainPoints', { count: competitor.painPoints.length })}
>>>>>>> upstream/develop
                  </h4>
                  <div className="space-y-2">
                    {competitor.painPoints.length === 0 ? (
                      <p className="text-sm text-muted-foreground italic">
<<<<<<< HEAD
                        未识别到痛点
=======
                        {t('competitorAnalysis.noPainPointsIdentified')}
>>>>>>> upstream/develop
                      </p>
                    ) : (
                      competitor.painPoints.map((painPoint) => (
                        <div
                          key={painPoint.id}
                          className="rounded bg-muted/50 p-3 space-y-2"
                        >
                          <div className="flex items-start gap-2">
                            <Badge
                              variant={
                                painPoint.severity === 'high'
                                  ? 'destructive'
                                  : painPoint.severity === 'medium'
                                  ? 'default'
                                  : 'secondary'
                              }
                              className="mt-0.5"
                            >
                              {painPoint.severity}
                            </Badge>
                            <div className="flex-1">
                              <p className="text-sm font-medium">
                                {painPoint.description}
                              </p>
                              {painPoint.source && (
                                <div className="mt-2">
                                  <span className="text-xs text-muted-foreground">
<<<<<<< HEAD
                                    Source: <span className="italic">{painPoint.source}</span>
=======
                                    {t('competitorAnalysis.source')} <span className="italic">{painPoint.source}</span>
>>>>>>> upstream/develop
                                  </span>
                                </div>
                              )}
                              {painPoint.frequency && (
                                <div className="mt-1">
                                  <span className="text-xs text-muted-foreground">
<<<<<<< HEAD
                                    Frequency: {painPoint.frequency}
=======
                                    {t('competitorAnalysis.frequency')} {painPoint.frequency}
>>>>>>> upstream/develop
                                  </span>
                                </div>
                              )}
                              {painPoint.opportunity && (
                                <div className="mt-1">
                                  <span className="text-xs text-muted-foreground">
<<<<<<< HEAD
                                    Opportunity:{' '}
=======
                                    {t('competitorAnalysis.opportunity')}{' '}
>>>>>>> upstream/develop
                                    <span className="font-medium text-foreground">
                                      {painPoint.opportunity}
                                    </span>
                                  </span>
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            ))}

            {/* Insights Summary */}
            {analysis.insightsSummary && (
              <div className="rounded-lg bg-primary/5 border border-primary/20 p-4 space-y-3">
<<<<<<< HEAD
                <h4 className="text-sm font-semibold">市场洞察总结</h4>

                {analysis.insightsSummary.topPainPoints.length > 0 && (
                  <div>
                    <p className="text-xs font-medium text-muted-foreground mb-1">主要痛点：</p>
=======
                <h4 className="text-sm font-semibold">{t('competitorAnalysis.marketInsightsSummary')}</h4>

                {analysis.insightsSummary.topPainPoints.length > 0 && (
                  <div>
                    <p className="text-xs font-medium text-muted-foreground mb-1">{t('competitorAnalysis.topPainPoints')}</p>
>>>>>>> upstream/develop
                    <ul className="text-sm space-y-1">
                      {analysis.insightsSummary.topPainPoints.map((point, idx) => (
                        <li key={idx} className="text-muted-foreground">• {point}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {analysis.insightsSummary.differentiatorOpportunities.length > 0 && (
                  <div>
<<<<<<< HEAD
                    <p className="text-xs font-medium text-muted-foreground mb-1">差异化机会：</p>
=======
                    <p className="text-xs font-medium text-muted-foreground mb-1">{t('competitorAnalysis.differentiatorOpportunities')}</p>
>>>>>>> upstream/develop
                    <ul className="text-sm space-y-1">
                      {analysis.insightsSummary.differentiatorOpportunities.map((opp, idx) => (
                        <li key={idx} className="text-muted-foreground">• {opp}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {analysis.insightsSummary.marketTrends.length > 0 && (
                  <div>
<<<<<<< HEAD
                    <p className="text-xs font-medium text-muted-foreground mb-1">市场趋势：</p>
=======
                    <p className="text-xs font-medium text-muted-foreground mb-1">{t('competitorAnalysis.marketTrends')}</p>
>>>>>>> upstream/develop
                    <ul className="text-sm space-y-1">
                      {analysis.insightsSummary.marketTrends.map((trend, idx) => (
                        <li key={idx} className="text-muted-foreground">• {trend}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        </ScrollArea>
      </DialogContent>
    </Dialog>
<<<<<<< HEAD
=======

    <AddCompetitorDialog
      open={showAddDialog}
      onOpenChange={setShowAddDialog}
      projectId={projectId}
    />
    </>
>>>>>>> upstream/develop
  );
}
