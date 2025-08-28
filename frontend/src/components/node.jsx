import React from 'react';
import { Handle } from '@xyflow/react';

export function CircleNode({ data }) {
  return (
    <div className="w-20 h-20 rounded-full bg-white text-black flex items-center justify-center relative">
      {data.label}
      {/* Example handles (optional) */}
      <Handle type="source" position="right" className="absolute right-0" />
      <Handle type="target" position="left" className="absolute left-0" />
    </div>
  );
}