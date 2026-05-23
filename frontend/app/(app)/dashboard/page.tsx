"use client";

import { useState, useEffect } from "react";
import { useAuth } from "@/lib/auth-context";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { getResearchHistory, ResearchHistoryItem } from "@/lib/api";

export default function DashboardPage() {
  const { user, token } = useAuth();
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

  // Calculate stats
  const totalResearch = history.length;
  const completedResearch = history.filter(item => item.status === "completed").length;
  const avgQuality = totalResearch > 0
    ? (history.reduce((acc, item) => acc + item.quality_score, 0) / totalResearch).toFixed(2)
    : "0.0";

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed": return "bg-green-500";
      case "failed": return "bg-red-500";
      case "in_progress": return "bg-blue-500";
      default: return "bg-gray-500";
    }
  };

  return (
    <div className="space-y-8">
      {/* Welcome Section */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Welcome back!</h1>
        <p className="text-gray-600 mt-2">
          Logged in as <span className="font-medium">{user?.email}</span>
        </p>
      </div>

      {/* Stats Card */}
      <Card>
        <CardHeader>
          <CardTitle>Your Stats</CardTitle>
          <CardDescription>Overview of your research activity</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <div className="text-3xl font-bold text-blue-600">{totalResearch}</div>
              <div className="text-sm text-gray-600 mt-1">Total Researches</div>
            </div>
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <div className="text-3xl font-bold text-green-600">{completedResearch}</div>
              <div className="text-sm text-gray-600 mt-1">Completed</div>
            </div>
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <div className="text-3xl font-bold text-purple-600">{avgQuality}</div>
              <div className="text-sm text-gray-600 mt-1">Avg Quality</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>Start a new research or view your history</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col sm:flex-row gap-4">
          <Button onClick={() => router.push("/research")} className="flex-1">
            Start New Research
          </Button>
          <Button 
            variant="outline" 
            className="flex-1" 
            onClick={() => router.push("/history")}
            disabled={history.length === 0}
          >
            View All History
          </Button>
        </CardContent>
      </Card>

      {/* Recent Research */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Research</CardTitle>
          <CardDescription>Your latest research queries</CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-8 text-gray-500">Loading history...</div>
          ) : error ? (
            <div className="text-center py-8 text-red-500">{error}</div>
          ) : history.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No research history yet. Start your first research to see results here!
            </div>
          ) : (
            <div className="space-y-3">
              {history.slice(0, 5).map((item) => (
                <div
                  key={item.id}
                  onClick={() => router.push(`/history/${item.id}`)}
                  className="border rounded-lg p-4 hover:bg-gray-50 cursor-pointer transition-colors"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-gray-900 truncate">{item.query}</p>
                      <div className="flex items-center gap-2 mt-2 text-sm text-gray-500">
                        <span>{formatDate(item.created_at)}</span>
                        <span>•</span>
                        <span>{item.iterations} iteration{item.iterations !== 1 ? 's' : ''}</span>
                        {item.quality_score > 0 && (
                          <>
                            <span>•</span>
                            <span>Quality: {item.quality_score.toFixed(2)}</span>
                          </>
                        )}
                      </div>
                    </div>
                    <div className="ml-4 flex items-center gap-2">
                      <Badge className={`${getStatusColor(item.status)} text-white`}>
                        {item.status}
                      </Badge>
                    </div>
                  </div>
                </div>
              ))}
              {history.length > 5 && (
                <Button 
                  variant="outline" 
                  className="w-full mt-4"
                  onClick={() => router.push("/history")}
                >
                  View All ({history.length} total)
                </Button>
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
