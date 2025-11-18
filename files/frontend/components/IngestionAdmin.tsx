"use client";
import React, { useState, useEffect } from "react";
import axios from "axios";

export default function IngestionAdmin() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [queue, setQueue] = useState<any[]>([]);
  const [status, setStatus] = useState<string>("");

  const fetchQueue = () => {
    axios
      .get("/api/admin/ingestion-queue", {
        headers: { "x-api-key": process.env.NEXT_PUBLIC_ADMIN_API_KEY || "changeme" },
      })
      .then((res) => setQueue(res.data))
      .catch(() => setQueue([]));
  };

  useEffect(() => {
    fetchQueue();
  }, []);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSelectedFile(e?.target?.files?.[0] || null);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setStatus("Uploading...");
    let form = new FormData();
    form.append("file", selectedFile);
    try {
      await axios.post("/api/ingest", form, {
        headers: {
          "x-api-key": process.env.NEXT_PUBLIC_ADMIN_API_KEY || "changeme",
        },
      });
      setStatus("Queued for ingestion");
      fetchQueue();
    } catch (e) {
      setStatus("Upload failed");
    }
  };

  return (
    <section className="my-8 border rounded p-4">
      <h2 className="font-semibold mb-2">Admin / PDF Ingestion</h2>
      <p>Upload research reports, monitor queue, preview embeddings</p>
      <div className="mt-4 flex gap-2 items-center">
        <input type="file" onChange={handleFileChange} />
        <button
          disabled={!selectedFile}
          className={`px-4 py-1 rounded ${selectedFile ? "bg-green-600 text-white" : "bg-gray-300"}`}
          onClick={handleUpload}
        >
          Upload
        </button>
        <span className="ml-2 text-sm">{status}</span>
      </div>
      <div className="mt-6">
        <h4 className="font-semibold">Ingestion Queue</h4>
        <ul>
          {queue.map((q) => (
            <li key={q.id}>
              {q.filename} – <span className="text-sm text-gray-600">{q.status}</span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}