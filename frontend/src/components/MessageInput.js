import React, { useState, useRef, useEffect } from 'react';
import { Send, Paperclip } from 'lucide-react';
import './MessageInput.css';

const MessageInput = ({ onSendMessage, isLoading, disabled }) => {
  const [message, setMessage] = useState('');
  const textareaRef = useRef(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [message]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (message.trim() && !isLoading && !disabled) {
      onSendMessage(message.trim());
      setMessage('');
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      // For now, just add the filename to the message
      // In a real implementation, you'd upload the file and get a URL
      setMessage(prev => prev + `\n[Attached file: ${file.name}]`);
    }
  };

  return (
    <div className="message-input-container">
      <form onSubmit={handleSubmit} className="message-input-form">
        <div className="message-input-wrapper">
          <textarea
            ref={textareaRef}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type your message here..."
            className="message-input"
            rows={1}
            maxLength={4000}
            disabled={isLoading || disabled}
          />
          
          <div className="message-input-actions">
            <label className="file-upload-label">
              <input
                type="file"
                onChange={handleFileUpload}
                style={{ display: 'none' }}
                disabled={isLoading || disabled}
              />
              <Paperclip size={20} className="file-upload-icon" />
            </label>
            
            <button
              type="submit"
              className="send-button"
              disabled={!message.trim() || isLoading || disabled}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
        
        <div className="message-input-footer">
          <span className="character-count">
            {message.length}/4000
          </span>
          <span className="input-hint">
            Press Enter to send, Shift+Enter for new line
          </span>
        </div>
      </form>
    </div>
  );
};

export default MessageInput;





