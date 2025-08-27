import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, AlertCircle, CheckCircle } from 'lucide-react';

const PDFUpload = ({ onUploadSuccess, onUploadError, isUploading }) => {
  const [uploadStatus, setUploadStatus] = useState(null);

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    if (rejectedFiles.length > 0) {
      const error = rejectedFiles[0].errors[0];
      setUploadStatus({ type: 'error', message: error.message });
      onUploadError?.(new Error(error.message));
      return;
    }

    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      setUploadStatus({ type: 'uploading', message: `Uploading ${file.name}...` });
      onUploadSuccess?.(file);
    }
  }, [onUploadSuccess, onUploadError]);

  const {
    getRootProps,
    getInputProps,
    isDragActive,
    isDragReject
  } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
    disabled: isUploading
  });

  const getDropzoneClasses = () => {
    let classes = "border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all duration-200 ";
    
    if (isUploading) {
      classes += "border-gray-300 bg-gray-50 cursor-not-allowed ";
    } else if (isDragReject) {
      classes += "border-red-300 bg-red-50 ";
    } else if (isDragActive) {
      classes += "border-medical-500 bg-medical-50 ";
    } else {
      classes += "border-gray-300 hover:border-medical-400 hover:bg-medical-50 ";
    }
    
    return classes;
  };

  const getStatusIcon = () => {
    if (uploadStatus?.type === 'error') {
      return <AlertCircle className="w-6 h-6 text-red-500" />;
    } else if (uploadStatus?.type === 'success') {
      return <CheckCircle className="w-6 h-6 text-green-500" />;
    } else if (isUploading) {
      return <Upload className="w-6 h-6 text-medical-500 animate-pulse" />;
    }
    return <FileText className="w-12 h-12 text-gray-400" />;
  };

  const getStatusMessage = () => {
    if (uploadStatus?.message) {
      return uploadStatus.message;
    } else if (isUploading) {
      return "Processing your PDF document...";
    } else if (isDragReject) {
      return "Please upload a valid PDF file (max 10MB)";
    } else if (isDragActive) {
      return "Drop your PDF file here";
    }
    return "Drag & drop your medical PDF here, or click to browse";
  };

  const getStatusColor = () => {
    if (uploadStatus?.type === 'error' || isDragReject) {
      return "text-red-600";
    } else if (uploadStatus?.type === 'success') {
      return "text-green-600";
    } else if (isUploading || isDragActive) {
      return "text-medical-600";
    }
    return "text-gray-600";
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div {...getRootProps()} className={getDropzoneClasses()}>
        <input {...getInputProps()} />
        
        <div className="flex flex-col items-center space-y-4">
          {getStatusIcon()}
          
          <div className="space-y-2">
            <p className={`text-lg font-medium ${getStatusColor()}`}>
              {getStatusMessage()}
            </p>
            
            {!isUploading && !uploadStatus && (
              <p className="text-sm text-gray-500">
                Upload medical documents, treatment guides, or prescription information
              </p>
            )}
          </div>
          
          {isUploading && (
            <div className="flex space-x-1">
              <div className="w-2 h-2 bg-medical-500 rounded-full animate-pulse" style={{'--i': 0}}></div>
              <div className="w-2 h-2 bg-medical-500 rounded-full animate-pulse" style={{'--i': 1}}></div>
              <div className="w-2 h-2 bg-medical-500 rounded-full animate-pulse" style={{'--i': 2}}></div>
            </div>
          )}
        </div>
      </div>
      
      {!isUploading && (
        <div className="mt-4 text-center">
          <p className="text-xs text-gray-500">
            Supported format: PDF • Maximum size: 10MB
          </p>
        </div>
      )}
    </div>
  );
};

export default PDFUpload;