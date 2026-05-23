"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Slider } from "@/components/ui/slider";

interface ResearchFormProps {
  onSubmit: (query: string, maxIterations: number) => void;
  isLoading: boolean;
}

export function ResearchForm({ onSubmit, isLoading }: ResearchFormProps) {
  const [query, setQuery] = useState("");
  const [maxIterations, setMaxIterations] = useState([3]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim().length >= 5) {
      onSubmit(query, maxIterations[0]);
    }
  };

  const charCount = query.length;
  const isValid = charCount >= 5 && charCount <= 500;

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label htmlFor="query" className="block text-sm font-medium text-gray-700 mb-2">
          Research Query
        </label>
        <Input
          id="query"
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="What would you like to research?"
          disabled={isLoading}
          maxLength={500}
          className="w-full"
        />
        <div className="flex justify-between items-center mt-1">
          <span className={`text-xs ${isValid ? "text-gray-500" : "text-red-500"}`}>
            {charCount}/500 characters {charCount < 5 && "(minimum 5)"}
          </span>
        </div>
      </div>

      <div>
        <label htmlFor="maxIterations" className="block text-sm font-medium text-gray-700 mb-2">
          Max Iterations: {maxIterations[0]}
        </label>
        <Slider
          id="maxIterations"
          min={1}
          max={10}
          step={1}
          value={maxIterations}
          onValueChange={setMaxIterations}
          disabled={isLoading}
          className="w-full"
        />
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>1</span>
          <span>10</span>
        </div>
      </div>

      <Button type="submit" disabled={!isValid || isLoading} className="w-full">
        {isLoading ? "Researching..." : "Start Research"}
      </Button>
    </form>
  );
}
