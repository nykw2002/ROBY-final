'use client';

import { useRouter } from 'next/navigation';
import TemplateForm from '@/components/TemplateForm';
import { templateApi } from '@/lib/api';
import { TemplateCreate } from '@/lib/types';

export default function CreateTemplate() {
  const router = useRouter();

  const handleSubmit = async (data: TemplateCreate) => {
    await templateApi.create(data);
    router.push('/');
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Create New Template</h1>
        <p className="mt-2 text-gray-600">
          Define a reusable template for analyzing PPR documents
        </p>
      </div>

      <div className="bg-white rounded-lg shadow p-8">
        <TemplateForm onSubmit={handleSubmit} submitLabel="Create Template" />
      </div>
    </div>
  );
}
