import Link from 'next/link';

export default function Home() {
  return (
    <main>
      <h1 className="text-2xl font-bold">CLSA Equity Research Platform</h1>
      <p>Welcome! Select a ticker or upload a PDF to get started.</p>
      <ul className="list-disc ml-8 my-6">
        <li>
          <Link className="text-blue-600 underline" href="/research">
            Research Viewer
          </Link>
        </li>
        <li>
          <Link className="text-blue-600 underline" href="/admin">
            Admin Ingestion
          </Link>
        </li>
      </ul>
      <div>
        <span className="text-xs text-gray-500">
          Demo seed tickers: <strong>RIL</strong>, <strong>AMZN</strong>
        </span>
      </div>
    </main>
  )
}