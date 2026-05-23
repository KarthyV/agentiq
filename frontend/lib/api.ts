

// API Types
export interface LoginResponse {
  access_token: string;
  user_id: number;
  email: string;
}

export interface RegisterResponse {
  access_token: string;
  user_id: number;
  email: string;
}

export interface ResearchEvent {
  event_type: string;
  agent?: string;
  data?: Record<string, unknown>;
  progress?: string;
}

export interface ResearchResponse {
  report: string;
  quality_score: number;
  sources: Array<{
    title: string;
    url: string;
    match: { score: number };
  }>;
}

export interface ResearchHistoryItem {
  id: number;
  query: string;
  status: string;
  final_report: string | null;
  draft_report: string | null;
  quality_score: number;
  sources: string; // JSON string
  research_notes: string; // JSON string
  tokens_used: number;
  cost_estimate: number;
  iterations: number;
  created_at: string;
  updated_at: string;
  user_id: number;
  report: string | null;
}

// Login API
export const login = async (email: string, password: string): Promise<LoginResponse> => {
  try {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Login failed');
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error during login:', error);
    throw error;
  }
};

// Register API
export const register = async (
  email: string,
  password: string,
  full_name: string
): Promise<RegisterResponse> => {
  try {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password, full_name }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Registration failed');
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error during registration:', error);
    throw error;
  }
};

// Research Stream Generator
export async function* researchStream(
  query: string,
  maxIterations: number,
  token: string
): AsyncGenerator<ResearchEvent | ResearchResponse, void, unknown> {
  try {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/research/query`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ query, max_iterations: maxIterations }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Research query failed');
    }

    const reader = response.body?.getReader();
    if (!reader) throw new Error('No response body');

    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');

      // Keep the last incomplete line in the buffer
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const jsonStr = line.slice(6).trim();
          if (jsonStr) {
            try {
              const event = JSON.parse(jsonStr);
              yield event;
            } catch (e) {
              console.error('Failed to parse event:', e);
            }
          }
        }
      }
    }
  } catch (error) {
    console.error('Error during research stream:', error);
    throw error;
  }
}

// Get Research History
export const getResearchHistory = async (token: string): Promise<ResearchHistoryItem[]> => {
  try {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/research/history`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch research history');
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error fetching research history:', error);
    throw error;
  }
};

// Get Single Research Item (fetches all and filters by ID since backend doesn't have single endpoint)
export const getResearchItem = async (id: number, token: string): Promise<ResearchHistoryItem> => {
  try {
    // Fetch all history and find the specific item
    const allHistory = await getResearchHistory(token);
    const item = allHistory.find(h => h.id === id);
    
    if (!item) {
      throw new Error('Research item not found');
    }
    
    return item;
  } catch (error) {
    console.error('Error fetching research item:', error);
    throw error;
  }
};