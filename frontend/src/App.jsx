import React, { useState, useEffect } from 'react';
import { Heart, FileText, MessageCircle, Settings, Trash2 } from 'lucide-react';
import PDFUpload from './components/PDFUpload';
import ChatInterface from './components/ChatInterface';
import MedicalDisclaimer from './components/MedicalDisclaimer';
import { apiService } from './services/api';

function App() {
  const [sessionId, setSessionId] = useState(null);
  const [filename, setFilename] = useState(null);
  const [patientAge, setPatientAge] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);
  const [showDisclaimer, setShowDisclaimer] = useState(true);
  const [apiStatus, setApiStatus] = useState('checking');

  // Check API health on component mount
  useEffect(() => {
    checkApiHealth();
  }, []);

  const checkApiHealth = async () => {
    try {
      await apiService.healthCheck();
      setApiStatus('connected');
    } catch (err) {
      console.error('API health check failed:', err);
      setApiStatus('disconnected');
    }
  };

  const handleDisclaimerAccept = () => {
    setShowDisclaimer(false);
  };

  const handlePDFUpload = async (file) => {
    setIsUploading(true);
    setError(null);
    
    try {
      const response = await apiService.uploadPDF(file);
      setSessionId(response.session_id);
      setFilename(response.filename || file.name);
      console.log('PDF uploaded successfully:', response);
    } catch (err) {
      console.error('Upload error:', err);
      setError(err.message || 'Failed to upload PDF. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleAgeSet = (age) => {
    setPatientAge(age);
  };

  const handleNewSession = async () => {
    if (sessionId) {
      try {
        await apiService.deleteSession(sessionId);
      } catch (err) {
        console.error('Error deleting session:', err);
      }
    }
    
    setSessionId(null);
    setFilename(null);
    setPatientAge(null);
    setError(null);
  };

  const getStatusColor = () => {
    switch (apiStatus) {
      case 'connected': return 'text-green-600';
      case 'disconnected': return 'text-red-600';
      default: return 'text-yellow-600';
    }
  };

  const getStatusText = () => {
    switch (apiStatus) {
      case 'connected': return 'Connected';
      case 'disconnected': return 'Disconnected';
      default: return 'Checking...';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Medical Disclaimer Modal */}
      <MedicalDisclaimer 
        isVisible={showDisclaimer} 
        onAccept={handleDisclaimerAccept} 
      />

      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-medical-500 rounded-lg flex items-center justify-center">
                <Heart className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Patient Care Assistant</h1>
                <p className="text-sm text-gray-600">AI-powered medical information chatbot</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              {/* API Status */}
              <div className="flex items-center space-x-2">
                <div className={`w-2 h-2 rounded-full ${
                  apiStatus === 'connected' ? 'bg-green-500' : 
                  apiStatus === 'disconnected' ? 'bg-red-500' : 'bg-yellow-500'
                }`}></div>
                <span className={`text-sm ${getStatusColor()}`}>
                  {getStatusText()}
                </span>
              </div>
              
              {/* Session Info */}
              {sessionId && (
                <div className="flex items-center space-x-2 text-sm text-gray-600">
                  <FileText className="w-4 h-4" />
                  <span>{filename}</span>
                  {patientAge && (
                    <>
                      <span>•</span>
                      <span>Age: {patientAge}</span>
                    </>
                  )}
                </div>
              )}
              
              {/* New Session Button */}
              {sessionId && (
                <button
                  onClick={handleNewSession}
                  className="flex items-center space-x-2 px-3 py-2 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                  title="Start new session"
                >
                  <Trash2 className="w-4 h-4" />
                  <span>New Session</span>
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {apiStatus === 'disconnected' && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="flex items-center space-x-2 text-red-800">
              <Settings className="w-5 h-5" />
              <span className="font-medium">Connection Error</span>
            </div>
            <p className="text-red-700 text-sm mt-1">
              Unable to connect to the backend service. Please ensure the server is running.
            </p>
            <button
              onClick={checkApiHealth}
              className="mt-2 text-sm text-red-600 hover:text-red-800 underline"
            >
              Retry connection
            </button>
          </div>
        )}

        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
            <p className="text-red-800">{error}</p>
            <button
              onClick={() => setError(null)}
              className="mt-2 text-sm text-red-600 hover:text-red-800 underline"
            >
              Dismiss
            </button>
          </div>
        )}

        {!sessionId ? (
          /* Upload Phase */
          <div className="max-w-4xl mx-auto">
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold text-gray-900 mb-4">
                Upload Your Medical Document
              </h2>
              <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                Upload a PDF containing medical information, treatment guides, or prescription details. 
                Our AI will analyze the document and provide personalized recommendations based on your age and symptoms.
              </p>
            </div>
            
            <PDFUpload
              onUploadSuccess={handlePDFUpload}
              onUploadError={(err) => setError(err.message)}
              isUploading={isUploading}
            />
            
            <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
              <h3 className="font-semibold text-blue-900 mb-3">How it works:</h3>
              <div className="grid md:grid-cols-3 gap-4 text-sm text-blue-800">
                <div className="flex items-start space-x-2">
                  <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center text-xs font-bold">1</div>
                  <div>
                    <p className="font-medium">Upload PDF</p>
                    <p>Upload your medical document for analysis</p>
                  </div>
                </div>
                <div className="flex items-start space-x-2">
                  <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center text-xs font-bold">2</div>
                  <div>
                    <p className="font-medium">Provide Age</p>
                    <p>Enter your age for personalized recommendations</p>
                  </div>
                </div>
                <div className="flex items-start space-x-2">
                  <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center text-xs font-bold">3</div>
                  <div>
                    <p className="font-medium">Ask Questions</p>
                    <p>Chat with AI about treatments and remedies</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* Chat Phase */
          <div className="h-[calc(100vh-12rem)] bg-white rounded-lg shadow-sm border border-gray-200">
            <div className="h-full flex flex-col">
              <div className="flex items-center justify-between p-4 border-b border-gray-200">
                <div className="flex items-center space-x-3">
                  <MessageCircle className="w-5 h-5 text-medical-500" />
                  <h2 className="text-lg font-semibold text-gray-900">Medical Assistant Chat</h2>
                </div>
                <div className="text-sm text-gray-500">
                  Document: {filename}
                </div>
              </div>
              
              <ChatInterface
                sessionId={sessionId}
                patientAge={patientAge}
                onAgeSet={handleAgeSet}
                filename={filename}
              />
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600">
            <p className="mb-2">
              <strong>Medical Disclaimer:</strong> This tool provides informational content only. 
              Always consult healthcare professionals before making medical decisions.
            </p>
            <p>
              For emergencies, call 911 (US) or your local emergency number immediately.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;