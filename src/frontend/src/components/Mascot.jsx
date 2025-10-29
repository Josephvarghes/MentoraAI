// src/components/Mascot.jsx
import Lottie from 'lottie-react';
import explaining from '../assets/lottie/explaining.json';
import happy from '../assets/lottie/happy.json';
import concerned from '../assets/lottie/concerned.json';
import neutral from '../assets/lottie/neutral.json';

const animations = { explaining, happy, concerned, neutral };

export default function Mascot({ emotion = 'neutral', isSpeaking = false }) {
  const animation = animations[emotion] || neutral;
  return (
    <div className={`w-48 h-48 md:w-64 md:h-64 transition-transform duration-300 ${isSpeaking ? 'scale-105' : ''}`}>
      <Lottie 
        animationData={animation} 
        loop={true} 
        autoplay={true}
      />
    </div>
  );
}