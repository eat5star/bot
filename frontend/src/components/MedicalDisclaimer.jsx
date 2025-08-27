import React, { useState } from 'react';
import { AlertTriangle, X, Shield, Phone } from 'lucide-react';

const MedicalDisclaimer = ({ onAccept, isVisible = true }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  if (!isVisible) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          {/* Header */}
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-10 h-10 bg-warning-100 rounded-full flex items-center justify-center">
              <AlertTriangle className="w-6 h-6 text-warning-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">Important Medical Disclaimer</h2>
              <p className="text-sm text-gray-600">Please read carefully before using this service</p>
            </div>
          </div>

          {/* Main Content */}
          <div className="space-y-4">
            <div className="bg-warning-50 border border-warning-200 rounded-lg p-4">
              <h3 className="font-semibold text-warning-800 mb-2">⚠️ This is NOT a substitute for professional medical care</h3>
              <p className="text-warning-700 text-sm">
                This chatbot provides informational content only and should never replace consultation 
                with qualified healthcare professionals, diagnosis, or treatment decisions.
              </p>
            </div>

            <div className="grid md:grid-cols-2 gap-4">
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-2">
                  <Phone className="w-5 h-5 text-red-600" />
                  <h4 className="font-semibold text-red-800">Emergency Situations</h4>
                </div>
                <p className="text-red-700 text-sm">
                  For medical emergencies, call 911 (US) or your local emergency number immediately. 
                  Do not use this chatbot for urgent medical situations.
                </p>
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-2">
                  <Shield className="w-5 h-5 text-blue-600" />
                  <h4 className="font-semibold text-blue-800">Information Sources</h4>
                </div>
                <p className="text-blue-700 text-sm">
                  Information comes from uploaded documents and trusted medical databases. 
                  Always verify with your healthcare provider.
                </p>
              </div>
            </div>

            {/* Expandable detailed terms */}
            <div className="border border-gray-200 rounded-lg">
              <button
                onClick={() => setIsExpanded(!isExpanded)}
                className="w-full px-4 py-3 text-left font-medium text-gray-700 hover:bg-gray-50 rounded-lg transition-colors"
              >
                {isExpanded ? 'Hide' : 'Show'} Detailed Terms & Conditions
              </button>
              
              {isExpanded && (
                <div className="px-4 pb-4 text-sm text-gray-600 space-y-3">
                  <div>
                    <h5 className="font-semibold text-gray-800">Limitations of Service:</h5>
                    <ul className="list-disc list-inside space-y-1 mt-1">
                      <li>This service cannot diagnose medical conditions</li>
                      <li>Recommendations are general and may not apply to your specific situation</li>
                      <li>Age-based recommendations are approximations</li>
                      <li>Drug interactions and contraindications may not be comprehensive</li>
                    </ul>
                  </div>
                  
                  <div>
                    <h5 className="font-semibold text-gray-800">Your Responsibilities:</h5>
                    <ul className="list-disc list-inside space-y-1 mt-1">
                      <li>Consult healthcare professionals before starting any treatment</li>
                      <li>Provide accurate age and medical information</li>
                      <li>Do not rely solely on this service for medical decisions</li>
                      <li>Seek immediate medical attention for emergencies</li>
                    </ul>
                  </div>
                  
                  <div>
                    <h5 className="font-semibold text-gray-800">Privacy & Data:</h5>
                    <ul className="list-disc list-inside space-y-1 mt-1">
                      <li>Your uploaded documents are processed securely</li>
                      <li>Session data is temporary and not permanently stored</li>
                      <li>No personal health information is shared with third parties</li>
                    </ul>
                  </div>
                </div>
              )}
            </div>

            {/* Key Points Summary */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-semibold text-gray-800 mb-2">Key Points to Remember:</h4>
              <ul className="text-sm text-gray-700 space-y-1">
                <li>✓ Always consult your doctor before following any medical advice</li>
                <li>✓ This tool is for informational purposes only</li>
                <li>✓ Emergency situations require immediate professional care</li>
                <li>✓ Your uploaded documents help provide more relevant information</li>
                <li>✓ Age-appropriate recommendations are provided when possible</li>
              </ul>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex space-x-3 mt-6">
            <button
              onClick={onAccept}
              className="flex-1 bg-medical-500 text-white py-3 px-4 rounded-lg hover:bg-medical-600 focus:ring-2 focus:ring-medical-500 focus:ring-offset-2 transition-colors font-medium"
            >
              I Understand - Continue
            </button>
            <button
              onClick={() => window.close()}
              className="px-4 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 transition-colors"
            >
              Cancel
            </button>
          </div>
          
          <p className="text-xs text-gray-500 mt-3 text-center">
            By continuing, you acknowledge that you have read and understood this disclaimer.
          </p>
        </div>
      </div>
    </div>
  );
};

export default MedicalDisclaimer;