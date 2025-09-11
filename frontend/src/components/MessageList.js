import React from 'react';
import Message from './Message';
import './MessageList.css';

const MessageList = ({ messages, isLoading, error }) => {
  return (
    <div className="message-list">
      {messages.map((message) => (
        <Message key={message.id} message={message} />
      ))}
      
      {isLoading && (
        <div className="message assistant-message">
          <div className="message-content">
            <div className="loading-indicator">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        </div>
      )}
      
      {error && (
        <div className="message assistant-message error">
          <div className="message-content">
            <div className="error-message">
              <span className="error-icon">⚠️</span>
              {error}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MessageList;





