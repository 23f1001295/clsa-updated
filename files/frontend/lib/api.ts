import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function getResearch(ticker: string, companyName?: string): Promise<any> {
  const params = companyName ? { company_name: companyName } : {};
  return axios.get(`${API_URL}/api/research/${ticker}`, { params }).then(r => r.data);
}

export async function downloadResearchPDF(ticker: string): Promise<Blob> {
  return axios.get(`${API_URL}/api/research/${ticker}/pdf`, {
    responseType: 'blob'
  }).then(r => r.data);
}

export async function ingestPDF(file: File, ticker?: string, apiKey?: string): Promise<any> {
  const form = new FormData();
  form.append("file", file);
  if (ticker) form.append("ticker", ticker);
  return axios.post(`${API_URL}/api/ingest`, form, {
    headers: {
      ...(apiKey ? { "x-api-key": apiKey } : {})
    }
  }).then(r => r.data);
}