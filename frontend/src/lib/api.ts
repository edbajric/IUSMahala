export interface Post {
  id: number;
  heading: string;
  content: string;
  user_id: string;
  created_at?: string;
}

export interface AdvisorQuery {
  question: string;
}

export interface AdvisorResponse {
  answer: string;
  metrics: {
    latency_metrics: {
      total_latency: number;
    };
    cost_metrics: {
      cost_usd: number;
    };
    accuracy_metrics?: {
      score?: number;
    };
  };
}

const API_URL = process.env.NEXT_PUBLIC_API_URL;

if (!API_URL) {
  throw new Error('API URL is not defined. Set NEXT_PUBLIC_API_URL in .env.local');
}

// Centralized fetcher for GET and POST requests
export async function apiFetch<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(options?.headers || {}),
    },
    // credentials: 'include',
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({}));
    throw { status: res.status, ...error };
  }
  return res.json();
}

// Fetch all posts
export function fetchPosts(): Promise<Post[]> {
  return apiFetch<Post[]>('/api/v1/posts');
}

// Send advisor question
export function fetchAdvisorResponse(query: AdvisorQuery): Promise<AdvisorResponse> {
  return apiFetch<AdvisorResponse>('/api/v1/advisor/query', {
    method: 'POST',
    body: JSON.stringify(query),
  });
}
