"use client";

import { useState, useEffect } from "react";
import { useAuth } from "@/lib/auth-context";
import { useRouter, useParams } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { getResearchItem, ResearchHistoryItem } from "@/lib/api";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function HistoryDetailPage() {
  const { token } = useAuth();
  const router = useRouter();
  const params = useParams();
  const id = params.id as string;

  const [item, setItem] = useState<ResearchHistoryItem | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchItem = async () => {
      if (!token || !id) return;
      
      try {
        const data = await getResearchItem(parseInt(id), token);
        setItem(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load research");
      } finally {
        setIsLoading(false);
      }
    };

    fetchItem();
  }, [token, id]);

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleString("en-US", { 
      month: "long", 
      day: "numeric", 
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit"
    });
  };

  const getQualityColor = (score: number) => {
    if (score >= 0.7) return "bg-green-500";
    if (score >= 0.5) return "bg-yellow-500";
    return "bg-red-500";
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed": return "bg-green-500";
      case "failed": return "bg-red-500";
      case "in_progress": return "bg-blue-500";
      default: return "bg-gray-500";
    }
  };

  // Parse JSON strings
  const parseSources = (sourcesStr: string) => {
    try {
      return JSON.parse(sourcesStr);
    } catch {
      return [];
    }
  };

  const parseResearchNotes = (notesStr: string) => {
    try {
      return JSON.parse(notesStr);
    } catch {
      return [];
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-current border-r-transparent align-[-0.125em] motion-reduce:animate-[spin_1.5s_linear_infinite]" />
          <p className="mt-4 text-gray-600">Loading research details...</p>
        </div>
      </div>
    );
  }

  if (error || !item) {
    return (
      <div className="text-center py-12">
        <p className="text-red-500 mb-4">{error || "Research not found"}</p>
        <div className="flex gap-4 justify-center">
          <Button onClick={() => router.push("/history")} variant="outline">
            Back to History
          </Button>
          <Button onClick={() => router.push("/dashboard")}>
            Back to Dashboard
          </Button>
        </div>
      </div>
    );
  }

  const sources = parseSources(item.sources);
  const researchNotes = parseResearchNotes(item.research_notes);
  const reportText = item.final_report || item.draft_report || item.report || "No report available";

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <Badge className={`${getStatusColor(item.status)} text-white`}>
              {item.status}
            </Badge>
            {item.quality_score > 0 && (
              <Badge className={`${getQualityColor(item.quality_score)} text-white`}>
                Quality: {item.quality_score.toFixed(2)}
              </Badge>
            )}
          </div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">{item.query}</h1>
          <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600">
            <span>📅 {formatDate(item.created_at)}</span>
            <span>🔄 {item.iterations} iterations</span>
            {item.tokens_used > 0 && <span>🎯 {item.tokens_used.toLocaleString()} tokens</span>}
            {item.cost_estimate > 0 && <span>💰 ${item.cost_estimate.toFixed(4)}</span>}
          </div>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => router.push("/history")} variant="outline">
            Back to History
          </Button>
          <Button onClick={() => router.push("/dashboard")} variant="outline">
            Dashboard
          </Button>
        </div>
      </div>

      {/* Report */}
      <Card>
        <CardHeader>
          <CardTitle>Research Report</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="prose prose-gray max-w-none prose-headings:font-bold prose-h1:text-2xl prose-h2:text-xl prose-h3:text-lg prose-p:text-gray-700 prose-p:leading-relaxed prose-strong:text-gray-900 prose-strong:font-semibold prose-ul:list-disc prose-ol:list-decimal prose-li:text-gray-700">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {reportText}
            </ReactMarkdown>
          </div>
        </CardContent>
      </Card>

      {/* Sources */}
      {sources && sources.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Sources ({sources.length})</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {sources.map((source: any, index: number) => (
                <div key={index} className="border-l-4 border-blue-500 pl-4 py-2 bg-gray-50 rounded">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">
                        {index + 1}. {source.title}
                      </p>
                      <a
                        href={source.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-sm text-blue-600 hover:underline block mt-1"
                      >
                        {source.url}
                      </a>
                      {source.snippet && (
                        <p className="text-sm text-gray-600 mt-2">{source.snippet}</p>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Research Notes */}
      {researchNotes && researchNotes.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Research Notes ({researchNotes.length})</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {researchNotes.map((note: string, index: number) => (
                <div key={index} className="text-sm text-gray-700 p-3 bg-gray-50 rounded">
                  {note}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Metadata */}
      <Card>
        <CardHeader>
          <CardTitle>Metadata</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <span className="text-sm font-medium text-gray-600">Research ID:</span>
              <p className="text-gray-900">#{item.id}</p>
            </div>
            <div>
              <span className="text-sm font-medium text-gray-600">Status:</span>
              <p className="text-gray-900 capitalize">{item.status}</p>
            </div>
            <div>
              <span className="text-sm font-medium text-gray-600">Created:</span>
              <p className="text-gray-900">{formatDate(item.created_at)}</p>
            </div>
            <div>
              <span className="text-sm font-medium text-gray-600">Updated:</span>
              <p className="text-gray-900">{formatDate(item.updated_at)}</p>
            </div>
            <div>
              <span className="text-sm font-medium text-gray-600">Quality Score:</span>
              <p className="text-gray-900">{item.quality_score.toFixed(2)}</p>
            </div>
            <div>
              <span className="text-sm font-medium text-gray-600">Iterations:</span>
              <p className="text-gray-900">{item.iterations}</p>
            </div>
            <div>
              <span className="text-sm font-medium text-gray-600">Tokens Used:</span>
              <p className="text-gray-900">{item.tokens_used.toLocaleString()}</p>
            </div>
            <div>
              <span className="text-sm font-medium text-gray-600">Cost Estimate:</span>
              <p className="text-gray-900">${item.cost_estimate.toFixed(4)}</p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Actions */}
      <div className="flex gap-4 justify-center pb-8">
        <Button onClick={() => router.push("/research")}>
          Start New Research
        </Button>
        <Button onClick={() => router.push("/history")} variant="outline">
          View All History
        </Button>
      </div>
    </div>
  );
}
