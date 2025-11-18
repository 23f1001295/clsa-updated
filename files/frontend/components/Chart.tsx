import React from 'react'

// TODO: Integrate TradingView embeddable or fallback D3 chart

export default function Chart({ ticker }: { ticker: string }) {
  return (
    <div className="bg-white rounded shadow p-4">
      <h4 className="font-bold mb-1">Interactive Chart for {ticker}</h4>
      <div className="h-64 flex items-center justify-center text-gray-500">[Chart widget]</div>
    </div>
  )
}