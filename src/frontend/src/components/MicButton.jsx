// src/components/MicButton.jsx
export default function MicButton({ isRecording, onClick, disabled }) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`p-3 rounded-full flex items-center justify-center transition-all ${
        isRecording 
          ? 'bg-red-500 animate-pulse' 
          : 'bg-[var(--farm-green)] hover:bg-[var(--earth-brown)]'
      } text-white disabled:opacity-50 disabled:cursor-not-allowed shadow-md`}
      title={isRecording ? "Listening..." : "Speak"}
    >
      {isRecording ? (
        <span className="text-sm">⏹️</span>
      ) : (
        <span className="text-lg">🎤</span>
      )}
    </button>
  );
}