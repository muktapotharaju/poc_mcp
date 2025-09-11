import React from 'react';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import './Message.css';

const Message = ({ message }) => {
  const { role, content, timestamp, metadata } = message;
  const isAssistant = role === 'assistant';
  
  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  const getAgentBadge = () => {
    if (!isAssistant || !metadata?.agentType) return null;
    
    const agentColors = {
      'rag': '#3b82f6',
      'mcp': '#10b981',
      'router': '#8b5cf6',
      'general': '#6b7280'
    };
    
    const color = agentColors[metadata.agentType] || '#6b7280';
    
    return (
      <div className="agent-badge" style={{ backgroundColor: color }}>
        {metadata.agentType.toUpperCase()}
      </div>
    );
  };

  const getConfidenceBadge = () => {
    if (!isAssistant || !metadata?.confidence) return null;
    
    const confidence = Math.round(metadata.confidence * 100);
    const color = confidence > 80 ? '#10b981' : confidence > 60 ? '#f59e0b' : '#ef4444';
    
    return (
      <div className="confidence-badge" style={{ backgroundColor: color }}>
        {confidence}%
      </div>
    );
  };

  return (
    <div className={`message ${isAssistant ? 'assistant-message' : 'user-message'}`}>
      <div className="message-avatar">
        {isAssistant ? '🤖' : '👤'}
      </div>
      
      <div className="message-content">
        <div className="message-header">
          <span className="message-role">
            {isAssistant ? 'Assistant' : 'You'}
          </span>
          <span className="message-time">
            {formatTime(timestamp)}
          </span>
          {getAgentBadge()}
          {getConfidenceBadge()}
        </div>
        
        <div className="message-text markdown-content">
          <ReactMarkdown
            components={{
              code({ node, inline, className, children, ...props }) {
                const match = /language-(\w+)/.exec(className || '');
                return !inline && match ? (
                  <SyntaxHighlighter
                    style={tomorrow}
                    language={match[1]}
                    PreTag="div"
                    {...props}
                  >
                    {String(children).replace(/\n$/, '')}
                  </SyntaxHighlighter>
                ) : (
                  <code className={className} {...props}>
                    {children}
                  </code>
                );
              },
            }}
          >
            {content}
          </ReactMarkdown>
        </div>
        
        {metadata?.routingInfo && (
          <div className="routing-info">
            <small>
              Routed to: {metadata.routingInfo.selected_agent} 
              (Confidence: {Math.round(metadata.routingInfo.routing_confidence * 100)}%)
            </small>
          </div>
        )}
      </div>
    </div>
  );
};

export default Message;





