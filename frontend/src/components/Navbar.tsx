// src/components/Navbar.tsx
import Link from 'next/link';
import React from 'react';

export default function Navbar() {
  return (
    <nav className="w-full bg-gray-900 text-white py-3 px-6 flex items-center justify-between shadow">
      <div className="font-bold text-lg">IUS Mahala</div>
      <div className="space-x-4">
        <Link href="/feed" className="hover:underline">
          Feed
        </Link>
        <Link href="/advisor" className="hover:underline">
          Advisor
        </Link>
      </div>
    </nav>
  );
}
