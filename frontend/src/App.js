import React, { useState, useEffect, useRef } from 'react';
import ChatInterface from './components/ChatInterface';
import Sidebar from './components/Sidebar';
import logger from './utils/logger';
import './App.css';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [conversations, setConversations] = useState([]);
  const [currentConversationId, setCurrentConversationId] = useState(null);

  useEffect(() => {
    // Load conversations from localStorage
    const savedConversations = localStorage.getItem('conversations');
    if (savedConversations) {
      const parsedConversations = JSON.parse(savedConversations);
      setConversations(parsedConversations);
      logger.info(`Loaded ${parsedConversations.length} conversations from localStorage`);
    } else {
      logger.info('No saved conversations found in localStorage');
    }
  }, []);

  useEffect(() => {
    // Save conversations to localStorage
    localStorage.setItem('conversations', JSON.stringify(conversations));
  }, [conversations]);

  const createNewConversation = () => {
    const newConversationId = Date.now().toString();
    logger.logUserAction('create_new_conversation', { conversationId: newConversationId });
    
    setCurrentConversationId(newConversationId);
    setConversations(prev => [
      {
        id: newConversationId,
        title: 'New Chat',
        messages: [],
        createdAt: new Date().toISOString()
      },
      ...prev
    ]);
  };

  const deleteConversation = (conversationId) => {
    logger.logUserAction('delete_conversation', { conversationId });
    setConversations(prev => prev.filter(conv => conv.id !== conversationId));
    if (currentConversationId === conversationId) {
      setCurrentConversationId(null);
      logger.info(`Deleted current conversation: ${conversationId}`);
    }
  };

  const updateConversation = (conversationId, updates) => {
    logger.debug(`Updating conversation ${conversationId}`, updates);
    setConversations(prev =>
      prev.map(conv =>
        conv.id === conversationId
          ? { ...conv, ...updates }
          : conv
      )
    );
  };

  return (
    <div className="app">
      <Sidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        conversations={conversations}
        currentConversationId={currentConversationId}
        onConversationSelect={setCurrentConversationId}
        onNewConversation={createNewConversation}
        onDeleteConversation={deleteConversation}
      />

      <div className="main-content">
        <ChatInterface
          conversationId={currentConversationId}
          onConversationUpdate={updateConversation}
          onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
          onCreateNewConversation={createNewConversation}
        />
      </div>
    </div>
  );
}

export default App;
