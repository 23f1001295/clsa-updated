import React from "react"

// TODO: Conversation UI, provenance per message, follow-ups

export default function Chat() {
  return (
    <div className="border rounded p-4 mt-2">
      <h4 className="font-semibold">AI Analyst Q&A</h4>
      <div>
        <p>[Chat messages]</p>
        <input className="mt-2 border px-2 py-1 w-full" placeholder="Ask a question..." />
      </div>
    </div>
  )
}