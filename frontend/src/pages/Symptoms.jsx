import { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { submitDiagnosis } from '../services/api';

const Symptoms = () => {
  const [messages, setMessages] = useState([
    {
      role: 'ai',
      content: 'Hello. I am the MedAlign AI Assistant. To help me understand what you are experiencing, could you describe your primary symptoms in detail?'
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const navigate = useNavigate();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || loading) return;

    const userMessage = inputValue.trim();
    const newMessages = [...messages, { role: 'user', content: userMessage }];
    setMessages(newMessages);
    setInputValue('');
    setLoading(true);

    try {
      const patientId = localStorage.getItem('patientId');
      if (!patientId) {
        navigate('/');
        return;
      }

      // Call API to submit diagnosis with the conversation history
      const response = await submitDiagnosis({
        patient_id: parseInt(patientId),
        messages: newMessages,
      });

      // Handle clarification question or final diagnosis
      if (response.data.is_clarification) {
        setMessages(prev => [...prev, { role: 'ai', content: response.data.message }]);
        setLoading(false);
      } else {
        // Navigate to result page with diagnosis data
        navigate('/result', { state: { diagnosis: response.data } });
      }
    } catch (err) {
      setMessages(prev => [...prev, { role: 'ai', content: 'Sorry, I encountered an error processing your symptoms. Please try again.' }]);
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col relative bg-surface text-on-surface antialiased overflow-hidden">
      {/* Main Chat Canvas */}
      <div className="flex-1 overflow-y-auto px-4 md:px-8 max-w-container-max mx-auto w-full flex flex-col relative scroll-smooth pb-48 pt-8">
        {/* Timestamp */}
        <div className="text-center mb-8">
          <span className="inline-block bg-surface-variant text-on-surface-variant text-label-sm font-label-sm px-3 py-1 rounded-full">
            Today, {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </span>
        </div>

        {/* Dialogue Container */}
        <div className="flex flex-col gap-6">
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex items-end gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {msg.role === 'ai' && (
                <div className="w-10 h-10 rounded-full bg-secondary text-on-secondary flex items-center justify-center flex-shrink-0 shadow-sm">
                  <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>robot_2</span>
                </div>
              )}
              
              <div className={`max-w-[85%] md:max-w-[70%] p-4 shadow-[0_4px_20px_rgba(26,35,126,0.05)] text-body-md font-body-md ${
                msg.role === 'user'
                  ? 'bg-primary text-on-primary rounded-2xl rounded-br-sm'
                  : 'bg-primary-container text-on-primary-container rounded-2xl rounded-bl-sm'
              }`}>
                {msg.content}
              </div>

              {msg.role === 'user' && (
                <div className="w-10 h-10 rounded-full bg-surface-variant text-on-surface-variant flex items-center justify-center flex-shrink-0 shadow-sm">
                  <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>person</span>
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="flex items-end gap-3 justify-start">
              <div className="w-10 h-10 rounded-full bg-secondary text-on-secondary flex items-center justify-center flex-shrink-0 shadow-sm">
                <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>robot_2</span>
              </div>
              <div className="bg-primary-container text-on-primary-container rounded-2xl rounded-bl-sm p-4 shadow-sm flex items-center gap-1">
                <div className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '0ms' }}></div>
                <div className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '150ms' }}></div>
                <div className="w-2 h-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: '300ms' }}></div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Bottom Input & Suggestions Area */}
      <div className="absolute bottom-0 left-0 w-full z-40 bg-gradient-to-t from-surface via-surface to-transparent pt-12 pb-4 px-4 md:px-8">
        <div className="max-w-container-max mx-auto w-full flex flex-col gap-4">
          {/* Quick Suggestions */}
          <div className="flex overflow-x-auto gap-3 pb-2 no-scrollbar px-1">
            <button type="button" onClick={() => setInputValue('I have a stiff neck')} className="whitespace-nowrap border-2 border-primary text-primary hover:bg-primary hover:text-on-primary transition-colors rounded-full px-4 py-2 text-label-sm font-label-sm flex items-center gap-2 bg-surface">
              <span className="material-symbols-outlined text-[18px]">personal_injury</span> Stiff Neck
            </button>
            <button type="button" onClick={() => setInputValue('I am experiencing mild nausea')} className="whitespace-nowrap border-2 border-primary text-primary hover:bg-primary hover:text-on-primary transition-colors rounded-full px-4 py-2 text-label-sm font-label-sm flex items-center gap-2 bg-surface">
              <span className="material-symbols-outlined text-[18px]">sick</span> Mild Nausea
            </button>
            <button type="button" onClick={() => setInputValue('I have a high fever')} className="whitespace-nowrap border-2 border-primary text-primary hover:bg-primary hover:text-on-primary transition-colors rounded-full px-4 py-2 text-label-sm font-label-sm flex items-center gap-2 bg-surface">
              <span className="material-symbols-outlined text-[18px]">thermometer</span> High Fever
            </button>
            <button type="button" onClick={() => setInputValue('My pain level is 7')} className="whitespace-nowrap border-2 border-primary text-primary hover:bg-primary hover:text-on-primary transition-colors rounded-full px-4 py-2 text-label-sm font-label-sm flex items-center gap-2 bg-surface">
              <span className="material-symbols-outlined text-[18px]">sentiment_dissatisfied</span> Pain Level 7
            </button>
          </div>

          {/* Input Field */}
          <form onSubmit={handleSubmit} className="relative flex items-center shadow-[0_4px_20px_rgba(26,35,126,0.05)] bg-surface-container-lowest rounded-full">
            <button type="button" className="absolute left-3 text-outline hover:text-primary transition-colors p-2 rounded-full flex items-center justify-center">
              <span className="material-symbols-outlined">add_circle</span>
            </button>
            <input
              className="w-full bg-transparent border-2 border-outline-variant focus:border-primary focus:ring-0 rounded-full py-4 pl-14 pr-16 text-body-md font-body-md text-on-surface placeholder:text-outline outline-none transition-colors"
              placeholder="Type your symptoms or answers here..."
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              disabled={loading}
            />
            <button 
              type="submit"
              disabled={!inputValue.trim() || loading}
              className="absolute right-2 top-1/2 -translate-y-1/2 bg-primary text-on-primary w-11 h-11 rounded-full flex items-center justify-center hover:bg-secondary transition-colors shadow-sm disabled:opacity-50"
            >
              <span className="material-symbols-outlined text-[20px]" style={{ fontVariationSettings: "'FILL' 1" }}>send</span>
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Symptoms;
