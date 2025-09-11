import React from 'react';
import { X, Plus, Trash2, MessageSquare } from 'lucide-react';
import './Sidebar.css';

const Sidebar = ({ 
  isOpen, 
  onClose, 
  conversations, 
  currentConversationId, 
  onConversationSelect, 
  onNewConversation, 
  onDeleteConversation 
}) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 1) {
      return 'Today';
    } else if (diffDays === 2) {
      return 'Yesterday';
    } else if (diffDays <= 7) {
      return `${diffDays - 1} days ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  return (
    <>
      {/* Overlay */}
      {isOpen && (
        <div className="sidebar-overlay" onClick={onClose} />
      )}
      
      {/* Sidebar */}
      <div className={`sidebar ${isOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
          <h3>Conversations</h3>
          <button className="close-sidebar" onClick={onClose}>
            <X size={20} />
          </button>
        </div>
        
        <div className="sidebar-content">
          <button className="new-conversation-btn" onClick={onNewConversation}>
            <Plus size={18} />
            <span>New Chat</span>
          </button>
          
          <div className="conversations-list">
            {conversations.length === 0 ? (
              <div className="empty-state">
                <MessageSquare size={48} />
                <p>No conversations yet</p>
                <span>Start a new chat to begin</span>
              </div>
            ) : (
              conversations.map((conversation) => (
                <div
                  key={conversation.id}
                  className={`conversation-item ${
                    currentConversationId === conversation.id ? 'active' : ''
                  }`}
                  onClick={() => onConversationSelect(conversation.id)}
                >
                  <div className="conversation-info">
                    <h4>{conversation.title}</h4>
                    <span className="conversation-date">
                      {formatDate(conversation.createdAt)}
                    </span>
                    {conversation.messages && conversation.messages.length > 0 && (
                      <span className="message-count">
                        {conversation.messages.length} message{conversation.messages.length !== 1 ? 's' : ''}
                      </span>
                    )}
                  </div>
                  
                  <button
                    className="delete-conversation-btn"
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteConversation(conversation.id);
                    }}
                    title="Delete conversation"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
        
        <div className="sidebar-footer">
          <div className="sidebar-info">
            <p>ChatBot v1.0.0</p>
            <p>Powered by LangGraph & React</p>
          </div>
        </div>
      </div>
    </>
  );
};

export default Sidebar;





