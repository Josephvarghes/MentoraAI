// src/hooks/useSpeechRecognition.js
import { useState } from 'react';
import axios from 'axios';

export const useSpeechRecognition = () => {
  const [isRecording, setIsRecording] = useState(false);

  const startRecording = async (onTranscript) => {
    if (isRecording) return;
    setIsRecording(true);

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      const chunks = [];

      mediaRecorder.ondataavailable = e => chunks.push(e.data);
      mediaRecorder.onstop = async () => {
        const blob = new Blob(chunks, { type: 'audio/webm' });
        const formData = new FormData();
        formData.append('audio', blob, 'speech.webm');

        try {
          const res = await axios.post('/api/stt', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
          });
          onTranscript(res.data.text);
        } catch (err) {
          console.error("STT error:", err);
        } finally {
          stream.getTracks().forEach(track => track.stop());
          setIsRecording(false);
        }
      };

      mediaRecorder.start();
      setTimeout(() => {
        if (mediaRecorder.state === 'recording') mediaRecorder.stop();
      }, 6000);
    } catch (err) {
      console.error("Mic access denied:", err);
      setIsRecording(false);
    }
  };

  return { isRecording, startRecording };
};