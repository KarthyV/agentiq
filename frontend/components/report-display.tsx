"use client";

import { ResearchResponse } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface ReportDisplayProps {
  report: ResearchResponse;
}

export function ReportDisplay({ report }: ReportDisplayProps) {
  const getQualityColor = (score: number) => {
    if (score >= 0.7) return "bg-green-500";
    if (score >= 0.5) return "bg-yellow-500";
    return "bg-red-500";
  };

  return (
    <div className="space-y-6">
      {/* Report Header */}
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Research Report</h2>
        <Badge className={`${getQualityColor(report.quality_score)} text-white`}>
          Quality: {report.quality_score.toFixed(2)}
        </Badge>
      </div>

      {/* Report Content */}
      <Card>
        <CardHeader>
          <CardTitle>Report</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="prose prose-gray max-w-none prose-headings:font-bold prose-h1:text-2xl prose-h2:text-xl prose-h3:text-lg prose-p:text-gray-700 prose-p:leading-relaxed prose-strong:text-gray-900 prose-strong:font-semibold prose-ul:list-disc prose-ol:list-decimal prose-li:text-gray-700">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {report.report}
            </ReactMarkdown>
          </div>
        </CardContent>
      </Card>

      {/* Sources Section */}
      {report.sources && report.sources.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Sources</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {report.sources.map((source, index) => (
                <div key={index} className="border-l-4 border-blue-500 pl-4">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <span className="font-medium text-gray-900">
                        {index + 1}. {source.title}
                      </span>
                      <a
                        href={source.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="block text-sm text-blue-600 hover:underline mt-1"
                      >
                        {source.url}
                      </a>
                    </div>
                    {source.match?.score !== undefined && (
                      <Badge variant="outline" className="ml-2">
                        {source.match.score.toFixed(2)}
                      </Badge>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
