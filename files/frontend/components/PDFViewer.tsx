import React from "react"

// TODO: Render paginated PDF with highlights for evidence

export default function PDFViewer({ src }: { src: string }) {
  return (
    <div className="border border-gray-300 rounded p-2 my-2">
      <p>PDF preview for <span className="font-mono">{src}</span></p>
    </div>
  )
}