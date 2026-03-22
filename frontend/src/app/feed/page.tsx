// src/app/feed/page.tsx
import { fetchPosts, Post } from '@/lib/api';
import React from 'react';

export const metadata = {
  title: 'Campus Feed',
  description: 'See the latest posts from the Mahala community.',
};

export default async function FeedPage() {
  let posts: Post[] = [];
  let error: string | null = null;
  try {
    posts = await fetchPosts();
  } catch (e: any) {
    error = e?.message || 'Failed to load posts.';
  }

  return (
    <main className="max-w-2xl mx-auto py-10 px-4">
      <h1 className="text-3xl font-bold mb-4">Campus Feed</h1>
      {error && <div className="text-red-600 mb-4">{error}</div>}
      <div className="space-y-4">
        {posts.length === 0 && !error && <div className="text-gray-500">No posts yet.</div>}
        {posts.map(post => (
          <div key={post.id} className="border rounded p-4 bg-white shadow-sm">
            <div className="font-semibold text-lg mb-1">{post.heading}</div>
            <div className="mb-2 text-gray-700">{post.content}</div>
            <div className="text-xs text-gray-500">User: {post.user_id}</div>
          </div>
        ))}
      </div>
    </main>
  );
}
