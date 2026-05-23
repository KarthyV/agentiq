"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { researchStream, ResearchEvent, ResearchResponse } from "@/lib/api";
import { ResearchForm } from "@/components/research-form";
import { ResearchProgress } from "@/components/research-progress";
import { ReportDisplay } from "@/components/report-display";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function ResearchPage() {
  const { token } = useAuth();
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [events, setEvents] = useState<ResearchEvent[]>([]);
  const [report, setReport] = useState<ResearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isComplete, setIsComplete] = useState(false);

  const handleSubmit = async (query: string, maxIterations: number) => {
    if (!token) return;

    setIsLoading(true);
    setEvents([]);
    setReport(null);
    setError(null);
    setIsComplete(false);

    try {
      // Consume the streaming events
      for await (const event of researchStream(query, maxIterations, token)) {
        console.log("Received event:", event);
        
        // Check if it's the final report - handle multiple possible structures
        const isCompleteEvent = event.event_type === "Complete" || event.event_type === "complete";
        const hasReport = "final_report" in event || "report" in event;
        const hasQualityScore = "quality_score" in event;
        const hasDataWithReport = event.data && ("final_report" in event.data || "report" in event.data);
        
        if (isCompleteEvent || hasQualityScore || hasReport || hasDataWithReport) {
          console.log("Processing as final report:", event);
          
          // Try to extract report from various possible structures
          let reportText = "";
          let qualityScore = 0;
          let sources: any[] = [];
          
          if (hasReport) {
            reportText = (event as any).final_report || (event as any).report;
            qualityScore = (event as any).quality_score || 0;
            sources = (event as any).sources || [];
          } else if (hasDataWithReport && event.data) {
            reportText = (event.data as any).final_report || (event.data as any).report;
            qualityScore = (event.data as any).quality_score || 0;
            sources = (event.data as any).sources || [];
          } else if (isCompleteEvent && event.data) {
            // Complete event might have everything in data
            const data = event.data as any;
            reportText = data.final_report || data.report || data.draft_report || "";
            qualityScore = data.quality_score || data.score || 0;
            sources = data.sources || [];
          }
          
          if (reportText) {
            const finalReport: ResearchResponse = {
              report: reportText,
              quality_score: qualityScore,
              sources: sources,
            };
            console.log("Setting report:", finalReport);
            setReport(finalReport);
            setIsComplete(true);
            // Don't add complete event to timeline if it has report
            continue;
          }
        }
        
        // It's a progress event
        setEvents((prev) => [...prev, event as ResearchEvent]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research failed");
      console.error("Research error:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setEvents([]);
    setReport(null);
    setIsComplete(false);
    setError(null);
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">AI Research</h1>
        <p className="text-gray-600 mt-2">
          Ask a question and let our multi-agent system research it for you
        </p>
      </div>

      {/* Research Form */}
      {!isLoading && !report && (
        <Card>
          <CardHeader>
            <CardTitle>New Research Query</CardTitle>
          </CardHeader>
          <CardContent>
            <ResearchForm onSubmit={handleSubmit} isLoading={isLoading} />
          </CardContent>
        </Card>
      )}

      {/* Error Display */}
      {error && (
        <Card className="border-red-500">
          <CardContent className="pt-6">
            <div className="text-red-600">
              <p className="font-semibold">Error:</p>
              <p>{error}</p>
            </div>
            <Button onClick={handleReset} variant="outline" className="mt-4">
              Try Again
            </Button>
          </CardContent>
        </Card>
      )}

      {/* Progress Display - Show during loading or when events exist but no report yet */}
      {(isLoading || (events.length > 0 && !report)) && (
        <Card>
          <CardHeader>
            <CardTitle>Research in Progress</CardTitle>
          </CardHeader>
          <CardContent>
            <ResearchProgress events={events} isComplete={isComplete} />
          </CardContent>
        </Card>
      )}

      {/* Report Display */}
      {report && (
        <div className="space-y-4">
          <ReportDisplay report={report} />
          <div className="flex gap-4">
            <Button onClick={handleReset}>Start New Research</Button>
            <Button variant="outline" onClick={() => router.push("/dashboard")}>
              Back to Dashboard
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
