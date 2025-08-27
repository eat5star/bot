import React, { useState } from 'react';
import { User, AlertCircle } from 'lucide-react';

const AgeInput = ({ onAgeSubmit, isRequired = false }) => {
  const [age, setAge] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    
    const ageNum = parseInt(age);
    
    if (!age || isNaN(ageNum)) {
      setError('Please enter a valid age');
      return;
    }
    
    if (ageNum < 0 || ageNum > 120) {
      setError('Please enter an age between 0 and 120');
      return;
    }
    
    setError('');
    onAgeSubmit(ageNum);
  };

  const getAgeCategory = (ageNum) => {
    if (ageNum < 2) return { category: 'Infant', color: 'text-purple-600', note: 'Specialized pediatric care required' };
    if (ageNum < 12) return { category: 'Child', color: 'text-blue-600', note: 'Pediatric dosing applies' };
    if (ageNum < 18) return { category: 'Adolescent', color: 'text-green-600', note: 'Transitional care considerations' };
    if (ageNum < 65) return { category: 'Adult', color: 'text-medical-600', note: 'Standard adult recommendations' };
    return { category: 'Senior', color: 'text-orange-600', note: 'Age-adjusted care may be needed' };
  };

  const ageNum = parseInt(age);
  const ageInfo = !isNaN(ageNum) && ageNum >= 0 && ageNum <= 120 ? getAgeCategory(ageNum) : null;

  return (
    <div className="w-full max-w-md mx-auto">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <User className="w-6 h-6 text-medical-500" />
          <h3 className="text-lg font-semibold text-gray-900">
            Patient Age {isRequired && <span className="text-red-500">*</span>}
          </h3>
        </div>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="age" className="block text-sm font-medium text-gray-700 mb-2">
              Enter your age to receive appropriate medical recommendations
            </label>
            <input
              type="number"
              id="age"
              value={age}
              onChange={(e) => setAge(e.target.value)}
              placeholder="Enter age (0-120)"
              min="0"
              max="120"
              className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-medical-500 focus:border-medical-500 transition-colors ${
                error ? 'border-red-300' : 'border-gray-300'
              }`}
              required={isRequired}
            />
            
            {error && (
              <div className="mt-2 flex items-center space-x-2 text-red-600">
                <AlertCircle className="w-4 h-4" />
                <span className="text-sm">{error}</span>
              </div>
            )}
          </div>
          
          {ageInfo && (
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">Age Category:</span>
                <span className={`text-sm font-semibold ${ageInfo.color}`}>
                  {ageInfo.category}
                </span>
              </div>
              <p className="text-xs text-gray-600">{ageInfo.note}</p>
            </div>
          )}
          
          <button
            type="submit"
            className="w-full bg-medical-500 text-white py-3 px-4 rounded-lg hover:bg-medical-600 focus:ring-2 focus:ring-medical-500 focus:ring-offset-2 transition-colors font-medium"
          >
            Continue with Age {age && `(${age})`}
          </button>
        </form>
        
        <div className="mt-4 p-3 bg-blue-50 rounded-lg">
          <p className="text-xs text-blue-800">
            <strong>Why we need your age:</strong> Medical recommendations vary significantly by age group. 
            This ensures you receive safe, age-appropriate treatment information.
          </p>
        </div>
      </div>
    </div>
  );
};

export default AgeInput;