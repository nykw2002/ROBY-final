'use client';

import Dashboard from '@/components/Dashboard';
import Link from 'next/link';

export default function Home() {
  return (
    <div>
      <div className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Template Dashboard</h1>
          <p className="mt-2 text-gray-600">
            Manage your PPR analysis templates and run analyses
          </p>
        </div>
        <Link
          href="/create"
          className="bg-blue-600 text-white px-6 py-3 rounded-md hover:bg-blue-700 font-medium"
        >
          + New Template
        </Link>
      </div>
      <Dashboard />
    </div>
  );
}
