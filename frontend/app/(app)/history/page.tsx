"use client";

import { useState, useEffect } from "react";
import { useAuth } from "@/lib/auth-context";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { getResearchHistory, ResearchHistoryItem } from "@/lib/api";

export default function HistoryPage() {
  const { token } = useAuth();
  const router = useRouter();
  const [history, setHistory] = useState<ResearchHistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchHistory = async () => {
      if (!token) return;
      
      try {
        const data = await getResearchHistory(token);
        setHistory(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load history");
      } finally {
        setIsLoading(false);
      }
    };

    fetchHistory();
  }, [token]);

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", { 
      month: "short", 
      day: "numeric", 
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit"
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed": return "bg-green-500";
      case "failed": return "bg-red-500";
      case "in_progress": return "bg-blue-500";
      default: return "bg-gray-500";
    }
  };

  const getQualityColor = (score: number) => {
    if (score >= 0.7) return "text-green-600";
    if (score >= 0.5) return "text-yellow-600";
    return "text-red-600";
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Research History</h1>
          <p className="text-gray-600 mt-2">
            All your past research queries and results
          </p>
        </div>
        <Button onClick={() => router.push("/dashboard")}>
          Back to Dashboard
        </Button>
      </div>

      {/* History List */}
      <Card>
        <CardHeader>
          <CardTitle>All Research ({history.length})</CardTitle>
          <CardDescription>Click on any item to view full details</CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-12 text-gray-500">
              <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-current border-r-transparent align-[-0.125em] motion-reduce:animate-[spin_1.5s_linear_infinite]" />
              <p className="mt-4">Loading history...</p>
            </div>
          ) : error ? (
            <div className="text-center py-12">
              <p className="text-red-500">{error}</p>
              <Button onClick={() => window.location.reload()} variant="outline" className="mt-4">
                Retry
              </Button>
            </div>
          ) : history.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-500 mb-4">
                No research history yet. Start your first research!
              </p>
              <Button onClick={() => router.push("/research")}>
                Start New Research
              </Button>
            </div>
          ) : (
            <div className="space-y-3">
              {history.map((item) => (
                <div
                  key={item.id}
                  onClick={() => router.push(`/history/${item.id}`)}
                  className="border rounded-lg p-4 hover:bg-gray-50 cursor-pointer transition-colors"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-2">
                        <Badge className={`${getStatusColor(item.status)} text-white`}>
                          {item.status}
                        </Badge>
                        {item.quality_score > 0 && (
                          <span className={`text-sm font-medium ${getQualityColor(item.quality_score)}`}>
                            Quality: {item.quality_score.toFixed(2)}
                          </span>
                        )}
                      </div>
                      <p className="font-medium text-gray-900 mb-2">{item.query}</p>
                      <div className="flex flex-wrap items-center gap-3 text-sm text-gray-500">
                        <span>📅 {formatDate(item.created_at)}</span>
                        <span>🔄 {item.iterations} iteration{item.iterations !== 1 ? 's' : ''}</span>
                        {item.tokens_used > 0 && (
                          <span>🎯 {item.tokens_used.toLocaleString()} tokens</span>
                        )}
                        {item.cost_estimate > 0 && (
                          <span>💰 ${item.cost_estimate.toFixed(4)}</span>
                        )}
                      </div>
                    </div>
                    <div className="text-blue-600">
                      <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                      </svg>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
