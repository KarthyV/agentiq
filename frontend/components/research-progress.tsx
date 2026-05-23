"use client";

import { ResearchEvent } from "@/lib/api";

interface ResearchProgressProps {
  events: ResearchEvent[];
  isComplete: boolean;
}

export function ResearchProgress({ events, isComplete }: ResearchProgressProps) {
  // Determine current step based on events and completion status
  const steps = ["start", "research", "writer", "critic", "complete"];
  
  // Calculate current step index based on event types
  let currentStepIndex = 0;
  if (isComplete) {
    currentStepIndex = steps.length; // All complete
  } else if (events.length > 0) {
    const lastEvent = events[events.length - 1];
    if (lastEvent.event_type.includes("critic") || lastEvent.agent === "critic") {
      currentStepIndex = 3;
    } else if (lastEvent.event_type.includes("writ") || lastEvent.agent === "writer") {
      currentStepIndex = 2;
    } else if (lastEvent.event_type.includes("research") || lastEvent.agent === "research") {
      currentStepIndex = 1;
    } else {
      currentStepIndex = 0;
    }
  }

  return (
    <div className="space-y-6">
      {/* Progress Steps */}
      <div className="flex items-center justify-between">
        {steps.map((step, index) => (
          <div key={step} className="flex items-center">
            <div className="flex flex-col items-center">
              <div
                className={`w-10 h-10 rounded-full flex items-center justify-center ${
                  index < currentStepIndex || (isComplete && index === steps.length - 1)
                    ? "bg-green-500 text-white"
                    : index === currentStepIndex && !isComplete
                    ? "bg-blue-500 text-white"
                    : "bg-gray-200 text-gray-500"
                }`}
              >
                {index < currentStepIndex || (isComplete && index === steps.length - 1) ? (
                  <svg
                    className="w-6 h-6"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M5 13l4 4L19 7"
                    />
                  </svg>
                ) : index === currentStepIndex && !isComplete ? (
                  <div className="animate-spin h-5 w-5 border-2 border-white border-t-transparent rounded-full" />
                ) : (
                  <span>{index + 1}</span>
                )}
              </div>
              <span className="text-xs mt-2 capitalize">{step}</span>
            </div>
            {index < steps.length - 1 && (
              <div
                className={`h-1 w-12 mx-2 ${
                  index < currentStepIndex ? "bg-green-500" : "bg-gray-200"
                }`}
              />
            )}
          </div>
        ))}
      </div>

      {/* Event Timeline */}
      <div className="mt-8">
        <h3 className="text-lg font-semibold mb-4">Event Timeline</h3>
        <div className="space-y-3 max-h-96 overflow-y-auto">
          {events.length === 0 ? (
            <p className="text-gray-500">Waiting for events...</p>
          ) : (
            events.map((event, index) => (
              <div
                key={index}
                className="border-l-4 border-blue-500 pl-4 py-2 bg-gray-50 rounded"
              >
                <div className="flex items-center justify-between">
                  <span className="font-medium capitalize">
                    {event.event_type}
                    {event.agent && ` - ${event.agent}`}
                  </span>
                  <span className="text-xs text-gray-500">
                    Step {index + 1}
                  </span>
                </div>
                {event.progress && (
                  <p className="text-sm text-gray-600 mt-1">{event.progress}</p>
                )}
                {/* Only show data if it's small and meaningful, not large objects */}
                {event.data && typeof event.data === "object" && Object.keys(event.data).length <= 3 && (
                  <div className="text-xs text-gray-500 mt-1">
                    {Object.entries(event.data).map(([key, value]) => (
                      <div key={key}>
                        <span className="font-medium">{key}:</span> {String(value).slice(0, 100)}
                        {String(value).length > 100 && "..."}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
