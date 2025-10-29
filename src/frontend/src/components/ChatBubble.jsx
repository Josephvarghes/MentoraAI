// src/components/ChatBubble.jsx
import { useState } from 'react';
import Sources from './Sources';

export default function ChatBubble({ message }) {
  const [showSources, setShowSources] = useState(false);

  return (
    <div className={`p-4 rounded-2xl max-w-[80%] ${
      message.role === 'user' 
        ? 'bg-[var(--sky-blue)] text-white ml-auto' 
        : 'bg-white border border-gray-200'
    }`}>
      <div className={message.role === 'user' ? 'text-white' : 'text-gray-800'}>
        {message.content}
      </div>
      
      {message.sources && message.sources.length > 0 && (
        <button 
          onClick={() => setShowSources(!showSources)}
          className="mt-2 text-xs text-[var(--farm-green)] underline hover:no-underline"
        >
          {showSources ? 'Hide sources' : 'View sources'}
        </button>
      )}
      
      {showSources && <Sources sources={message.sources} />}
    </div>
  );
}