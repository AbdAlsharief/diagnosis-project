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
      } else {
        // Render diagnosis as a rich chat message
        setMessages(prev => [...prev, { 
          role: 'ai', 
          isDiagnosis: true, 
          diagnosisData: response.data,
          content: 'Here is my assessment based on your symptoms:'
        }]);
      }
      setLoading(false);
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
              
              <div className={`max-w-[85%] md:max-w-[70%] p-4 shadow-[0_4px_20px_rgba(26,35,126,0.05)] text-body-md font-body-md flex flex-col gap-3 ${
                msg.role === 'user'
                  ? 'bg-primary text-on-primary rounded-2xl rounded-br-sm'
                  : 'bg-primary-container text-on-primary-container rounded-2xl rounded-bl-sm'
              }`}>
                {msg.content}
                
                {msg.isDiagnosis && msg.diagnosisData && (
                  <div className="mt-2 flex flex-col gap-4 bg-surface rounded-xl p-4 text-on-surface border border-outline-variant">
                    {/* Urgency */}
                    <div>
                      <span className="text-label-md font-label-md text-on-surface-variant uppercase tracking-wider block mb-1">Urgency Level</span>
                      <span className={`inline-flex px-3 py-1 rounded-full text-label-md font-label-md ${
                        msg.diagnosisData.urgency?.toLowerCase().includes('immediate') ? 'bg-error text-on-error' :
                        msg.diagnosisData.urgency?.toLowerCase().includes('24h') ? 'bg-orange-100 text-orange-800' :
                        'bg-secondary-container text-on-secondary-container'
                      }`}>
                        {msg.diagnosisData.urgency}
                      </span>
                    </div>

                    {/* Red Flags */}
                    {msg.diagnosisData.red_flags && msg.diagnosisData.red_flags.length > 0 && (
                      <div className="bg-error/10 border-l-4 border-error p-3 rounded-r-md">
                        <div className="flex items-center gap-2 text-error font-title-md mb-2">
                          <span className="material-symbols-outlined text-[20px]">warning</span>
                          Warning Signs
                        </div>
                        <ul className="list-disc list-inside text-body-sm space-y-1 text-error">
                          {msg.diagnosisData.red_flags.map((flag, i) => <li key={i}>{flag}</li>)}
                        </ul>
                      </div>
                    )}

                    {/* Conditions */}
                    {msg.diagnosisData.possible_conditions && msg.diagnosisData.possible_conditions.length > 0 && (
                      <div>
                        <span className="text-label-md font-label-md text-on-surface-variant uppercase tracking-wider block mb-2">Possible Conditions</span>
                        <div className="flex flex-col gap-2">
                          {msg.diagnosisData.possible_conditions.map((cond, i) => (
                            <div key={i} className="bg-surface-variant rounded-lg p-3">
                              <div className="flex justify-between items-start mb-1 gap-2">
                                <span className="font-title-md text-on-surface">{cond.condition}</span>
                                <span className="text-label-sm px-2 py-0.5 rounded-full bg-surface text-on-surface border border-outline-variant shadow-sm">{cond.likelihood}</span>
                              </div>
                              <p className="text-body-sm text-on-surface-variant">{cond.explanation}</p>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Recommendation */}
                    {msg.diagnosisData.recommendation && (
                      <div>
                        <span className="text-label-md font-label-md text-on-surface-variant uppercase tracking-wider block mb-1">Recommendation</span>
                        <p className="text-body-sm text-on-surface">{msg.diagnosisData.recommendation}</p>
                      </div>
                    )}

                    <div className="text-label-sm text-outline mt-2 pt-2 border-t border-outline-variant flex items-center gap-1">
                      <span className="material-symbols-outlined text-[14px]">info</span>
                      This is an AI assessment, not medical advice.
                    </div>
                  </div>
                )}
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
