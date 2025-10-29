// src/App.jsx
import { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import Mascot from './components/Mascot';
import MicButton from './components/MicButton';
import ChatBubble from './components/ChatBubble';
import { useSpeechRecognition } from './hooks/useSpeechRecognition';

export default function App() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);
  const { isRecording, startRecording } = useSpeechRecognition();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages, isLoading]);

  const handleSend = async (text) => {
    if (!text?.trim()) return;
    
    const userMsg = { role: 'user', content: text };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);
    setError(null);

    try {
      // Build chat history as [[q, a]]
      const chatHistory = [];
      for (let i = 0; i < messages.length - 1; i += 2) {
        if (messages[i].role === 'user' && messages[i + 1]?.role === 'ai') {
          chatHistory.push([messages[i].content, messages[i + 1].content]);
        }
      }

      const res = await axios.post('/api/chat', {
        question: text,
        chat_history: chatHistory
      });

      const aiMsg = {
        role: 'ai',
        content: res.data.text,
        emotion: res.data.emotion || 'neutral',
        sources: res.data.sources || []
      };
      setMessages(prev => [...prev, aiMsg]);

      // Play TTS
      setIsSpeaking(true);
      try {
        const ttsRes = await axios.post('/api/tts', { text: res.data.text }, { responseType: 'blob' });
        const url = URL.createObjectURL(ttsRes.data);
        const audio = new Audio(url);
        audio.onended = () => setIsSpeaking(false);
        audio.onerror = () => setIsSpeaking(false);
        audio.play();
      } catch (ttsErr) {
        setIsSpeaking(false);
      }
    } catch (err) {
      setError("Hmm... I'm having trouble. Please try again.");
      setMessages(prev => [...prev, { 
        role: 'ai', 
        content: "Let's try that again.", 
        emotion: "concerned" 
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleMicClick = () => {
    if (!isRecording) {
      startRecording(handleSend);
    }
  };

  const currentEmotion = messages[messages.length - 1]?.emotion || 'neutral';

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Header */}
      <header className="bg-[var(--farm-green)] text-white p-4 text-center shadow-md">
        <h1 className="text-xl font-bold">Krishi Sahayak</h1>
        <p className="text-sm opacity-90">Your friendly AI farming guide</p>
      </header>

      <div className="flex-1 flex flex-col md:flex-row max-w-6xl mx-auto w-full">
        {/* Avatar Panel */}
        <div className="w-full md:w-1/3 bg-white p-4 flex flex-col items-center justify-center border-r border-gray-200">
          <div className="relative">
            <Mascot emotion={currentEmotion} isSpeaking={isSpeaking} />
            {isSpeaking && (
              <div className="absolute -bottom-2 left-1/2 transform -translate-x-1/2 flex space-x-1">
                {[...Array(3)].map((_, i) => (
                  <div 
                    key={i} 
                    className="w-1 h-2 bg-[var(--sun-yellow)] rounded-full animate-pulse"
                    style={{ animationDelay: `${i * 0.1}s` }}
                  />
                ))}
              </div>
            )}
          </div>
          <p className="mt-2 text-sm text-gray-600 capitalize">
            {currentEmotion === 'explaining' ? 'Explaining...' :
             currentEmotion === 'happy' ? 'Happy to help!' :
             currentEmotion === 'concerned' ? 'Thinking carefully...' : 'Listening...'}
          </p>
        </div>

        {/* Chat Panel */}
        <div className="w-full md:w-2/3 p-4 flex flex-col">
          <div className="flex-1 overflow-y-auto mb-4 space-y-4 max-h-[70vh] pr-2">
            {messages.map((msg, i) => (
              <ChatBubble key={i} message={msg} />
            ))}
            
            {isLoading && (
              <div className="bg-gray-100 p-3 rounded-2xl max-w-xs self-start animate-pulse">
                <div className="h-4 bg-gray-300 rounded mb-2"></div>
                <div className="h-4 bg-gray-300 rounded w-3/4"></div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {error && (
            <div className="bg-red-50 text-red-700 p-2 rounded mb-3 text-sm">
              {error}
            </div>
          )}

          <div className="flex gap-2">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend(input)}
              placeholder="Ask about crops, MSP, DBT, or farming tips..."
              className="flex-1 border border-gray-300 p-3 rounded-full focus:outline-none focus:ring-2 focus:ring-[var(--farm-green)]"
              disabled={isLoading || isRecording}
            />
            <MicButton 
              isRecording={isRecording} 
              onClick={handleMicClick} 
              disabled={isLoading}
            />
          </div>
        </div>
      </div>
    </div>
  );
}