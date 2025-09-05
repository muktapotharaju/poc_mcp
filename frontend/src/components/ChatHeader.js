import React from 'react';
import { Menu, Trash2, RotateCcw } from 'lucide-react';
import './ChatHeader.css';

const ChatHeader = ({ onToggleSidebar, onClearMessages, messageCount, onCreateNewConversation }) => {
  return (
    <div className="chat-header">
      <div className="chat-header-left">
        <button
          className="sidebar-toggle"
          onClick={onToggleSidebar}
          aria-label="Toggle sidebar"
        >
          <Menu size={20} />
        </button>
        
        <div className="chat-title">
          <h2>ChatBot</h2>
          {messageCount > 0 && (
            <span className="message-count">
              {messageCount} message{messageCount !== 1 ? 's' : ''}
            </span>
          )}
        </div>
      </div>
      
      <div className="chat-header-right">
        {messageCount > 0 && (
          <button
            className="clear-chat-btn"
            onClick={onClearMessages}
            aria-label="Clear chat"
            title="Clear chat history"
          >
            <Trash2 size={18} />
            <span>Clear Chat</span>
          </button>
        )}
        
        <button
          className="new-chat-btn"
          onClick={onCreateNewConversation}
          aria-label="New chat"
          title="Start new chat"
        >
          <RotateCcw size={18} />
          <span>New Chat</span>
        </button>
      </div>
    </div>
  );
};

export default ChatHeader;


