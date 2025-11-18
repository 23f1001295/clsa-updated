"use client";
import React, { useState } from "react";

interface Evidence {
  source_id: string;
  page: number;
  text?: string;
  confidence_score?: number;
}

interface EvidencePopoverProps {
  claim: string;
  evidence: Evidence[];
  children: React.ReactNode;
}

export default function EvidencePopover({ claim, evidence, children }: EvidencePopoverProps) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <span className="relative inline-block">
      <span
        className="underline decoration-dotted cursor-help"
        onMouseEnter={() => setIsOpen(true)}
        onMouseLeave={() => setIsOpen(false)}
      >
        {children}
      </span>
      {isOpen && evidence.length > 0 && (
        <div className="absolute z-50 w-96 p-4 bg-white border border-gray-300 rounded-lg shadow-xl bottom-full left-0 mb-2">
          <div className="text-sm font-semibold mb-2">Evidence Sources:</div>
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {evidence.map((ev, idx) => (
              <div key={idx} className="text-xs border-l-4 border-blue-500 pl-2">
                <div className="font-medium">
                  {ev.source_id} (Page {ev.page})
                </div>
                {ev.text && (
                  <div className="text-gray-600 mt-1">
                    "{ev.text.substring(0, 150)}..."
                  </div>
                )}
                {ev.confidence_score && (
                  <div className="text-gray-500 mt-1">
                    Confidence: {(ev.confidence_score * 100).toFixed(1)}%
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </span>
  );
}

