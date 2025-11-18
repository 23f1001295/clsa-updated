"use client"
import IngestionAdmin from '../../components/IngestionAdmin'

export default function AdminPage() {
  return (
    <div className="p-4">
      <h1 className="text-2xl font-bold mb-6">Admin Ingestion</h1>
      <IngestionAdmin />
    </div>
  );
}