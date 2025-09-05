import React, { useState, useEffect, useRef } from 'react';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import ChatHeader from './ChatHeader';
import { sendMessage } from '../services/api';
import logger from '../utils/logger';
import './ChatInterface.css';

const ChatInterface = ({ conversationId, onConversationUpdate, onToggleSidebar, onCreateNewConversation }) => {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (conversationId) {
      // Load conversation messages from localStorage
      const savedMessages = localStorage.getItem(`messages_${conversationId}`);
      if (savedMessages) {
        const parsedMessages = JSON.parse(savedMessages);
        setMessages(parsedMessages);
        logger.info(`Loaded ${parsedMessages.length} messages for conversation ${conversationId}`);
      } else {
        setMessages([]);
        logger.info(`No saved messages found for conversation ${conversationId}`);
      }
    } else {
      setMessages([]);
    }
  }, [conversationId]);

  useEffect(() => {
    if (conversationId && messages.length > 0) {
      // Save messages to localStorage
      localStorage.setItem(`messages_${conversationId}`, JSON.stringify(messages));
      
      // Update conversation title with first user message
      const firstUserMessage = messages.find(msg => msg.role === 'user');
      if (firstUserMessage && messages.length === 2) {
        const title = firstUserMessage.content.slice(0, 50) + (firstUserMessage.content.length > 50 ? '...' : '');
        onConversationUpdate(conversationId, { title });
      }
    }
  }, [messages, conversationId, onConversationUpdate]);

  const handleSendMessage = async (message) => {
    if (!message.trim() || !conversationId) return;

    const startTime = performance.now();
    logger.logUserAction('send_message', { conversationId, messageLength: message.length });

    const userMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      logger.logChatMessage(conversationId, message, 'user');
      
      const response = await sendMessage(message, conversationId);
      
      const assistantMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.message,
        timestamp: new Date().toISOString(),
        metadata: {
          agentType: response.agent_used,
          confidence: response.confidence,
          routingInfo: response.metadata?.routing_info
        }
      };

      logger.logChatMessage(conversationId, response.message, 'assistant', {
        agentType: response.agent_used,
        confidence: response.confidence
      });

      setMessages(prev => [...prev, assistantMessage]);
      
      const duration = performance.now() - startTime;
      logger.logPerformance('message_processing', duration, {
        conversationId,
        agentType: response.agent_used,
        confidence: response.confidence
      });
    } catch (err) {
      setError('Failed to send message. Please try again.');
      logger.logError('handleSendMessage', err, { conversationId, message });
    } finally {
      setIsLoading(false);
    }
  };

  const clearMessages = () => {
    logger.logUserAction('clear_messages', { conversationId, messageCount: messages.length });
    setMessages([]);
    if (conversationId) {
      localStorage.removeItem(`messages_${conversationId}`);
      logger.info(`Cleared messages for conversation ${conversationId}`);
    }
  };

  if (!conversationId) {
    return (
      <div className="chat-interface">
        <div className="welcome-screen">
          <div className="welcome-content">
            <h1>Welcome to ChatBot</h1>
            <p>Your intelligent AI assistant with agentic capabilities</p>
            <div className="features">
              <div className="feature">
                <h3>🤖 Agentic AI</h3>
                <p>Powered by LangGraph for intelligent decision making</p>
              </div>
              <div className="feature">
                <h3>🎯 Smart Routing</h3>
                <p>Automatically routes queries to RAG or MCP backends</p>
              </div>
              <div className="feature">
                <h3>🔍 RAG Integration</h3>
                <p>Azure AI Search for document retrieval and Q&A</p>
              </div>
              <div className="feature">
                <h3>🗄️ MCP Protocol</h3>
                <p>MySQL database integration via Model Context Protocol</p>
              </div>
            </div>
            <button 
              className="new-chat-btn"
              onClick={() => {
                logger.logUserAction('start_new_chat', { from: 'welcome_screen' });
                onCreateNewConversation();
              }}
            >
              Start New Chat
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="chat-interface">
      <ChatHeader 
        onToggleSidebar={onToggleSidebar}
        onClearMessages={clearMessages}
        messageCount={messages.length}
        onCreateNewConversation={onCreateNewConversation}
      />
      
      <MessageList 
        messages={messages}
        isLoading={isLoading}
        error={error}
      />
      
      <div ref={messagesEndRef} />
      
      <MessageInput 
        onSendMessage={handleSendMessage}
        isLoading={isLoading}
        disabled={!conversationId}
      />
    </div>
  );
};

export default ChatInterface;


