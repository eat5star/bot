import React from 'react';
import ReactMarkdown from 'react-markdown';
import { User, Bot, FileText, Globe, ExternalLink, AlertTriangle } from 'lucide-react';

const ChatMessage = ({ message, isUser, sources = [], timestamp }) => {
  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  const isEmergencyMessage = (content) => {
    const emergencyKeywords = ['emergency', 'call 911', '🚨', 'immediate medical attention'];
    return emergencyKeywords.some(keyword => 
      content.toLowerCase().includes(keyword.toLowerCase())
    );
  };

  const SourceBadge = ({ source }) => {
    const isPDF = source.type === 'pdf';
    const icon = isPDF ? <FileText className="w-3 h-3" /> : <Globe className="w-3 h-3" />;
    const bgColor = isPDF ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800';
    
    return (
      <div className={`inline-flex items-center space-x-1 px-2 py-1 rounded-full text-xs font-medium ${bgColor}`}>
        {icon}
        <span>
          {isPDF ? `PDF Page ${source.page}` : source.source}
        </span>
        {source.confidence && (
          <span className="text-xs opacity-75">
            ({Math.round(source.confidence * 100)}%)
          </span>
        )}
      </div>
    );
  };

  if (isUser) {
    return (
      <div className="flex justify-end mb-4">
        <div className="flex items-start space-x-3 max-w-3xl">
          <div className="bg-medical-500 text-white rounded-lg px-4 py-3 shadow-sm">
            <p className="text-sm">{message}</p>
            {timestamp && (
              <p className="text-xs opacity-75 mt-1">{formatTimestamp(timestamp)}</p>
            )}
          </div>
          <div className="flex-shrink-0">
            <div className="w-8 h-8 bg-medical-500 rounded-full flex items-center justify-center">
              <User className="w-4 h-4 text-white" />
            </div>
          </div>
        </div>
      </div>
    );
  }

  const isEmergency = isEmergencyMessage(message);

  return (
    <div className="flex justify-start mb-4">
      <div className="flex items-start space-x-3 max-w-4xl">
        <div className="flex-shrink-0">
          <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
            isEmergency ? 'bg-red-500' : 'bg-gray-600'
          }`}>
            {isEmergency ? (
              <AlertTriangle className="w-4 h-4 text-white" />
            ) : (
              <Bot className="w-4 h-4 text-white" />
            )}
          </div>
        </div>
        
        <div className={`rounded-lg px-4 py-3 shadow-sm border ${
          isEmergency 
            ? 'bg-red-50 border-red-200' 
            : 'bg-white border-gray-200'
        }`}>
          <div className="prose prose-sm max-w-none">
            <ReactMarkdown
              components={{
                // Custom rendering for better medical content display
                p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
                strong: ({ children }) => <strong className="font-semibold text-gray-900">{children}</strong>,
                em: ({ children }) => <em className="italic text-gray-700">{children}</em>,
                ul: ({ children }) => <ul className="list-disc list-inside space-y-1 mb-2">{children}</ul>,
                ol: ({ children }) => <ol className="list-decimal list-inside space-y-1 mb-2">{children}</ol>,
                li: ({ children }) => <li className="text-sm">{children}</li>,
              }}
            >
              {message}
            </ReactMarkdown>
          </div>
          
          {sources && sources.length > 0 && (
            <div className="mt-4 pt-3 border-t border-gray-100">
              <p className="text-xs font-medium text-gray-600 mb-2">Sources:</p>
              <div className="flex flex-wrap gap-2">
                {sources.map((source, index) => (
                  <SourceBadge key={index} source={source} />
                ))}
              </div>
              
              {/* Show source details on hover/click */}
              <div className="mt-2 space-y-2">
                {sources.map((source, index) => (
                  <details key={index} className="text-xs">
                    <summary className="cursor-pointer text-gray-500 hover:text-gray-700">
                      View source content {index + 1}
                    </summary>
                    <div className="mt-1 p-2 bg-gray-50 rounded text-gray-600">
                      <p>{source.content}</p>
                      {source.url && (
                        <a 
                          href={source.url} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="inline-flex items-center space-x-1 text-blue-600 hover:text-blue-800 mt-1"
                        >
                          <span>View full source</span>
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      )}
                    </div>
                  </details>
                ))}
              </div>
            </div>
          )}
          
          {timestamp && (
            <p className="text-xs text-gray-400 mt-2">{formatTimestamp(timestamp)}</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default ChatMessage;