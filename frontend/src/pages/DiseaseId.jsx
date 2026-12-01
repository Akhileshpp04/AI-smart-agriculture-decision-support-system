import React, { useState, useRef } from 'react';
import DiseaseResultCard from '../components/DiseaseResultCard';
import {
  UploadCloud,
  Bug,
  Image as ImageIcon,
  AlertCircle,
  AlertTriangle
} from 'lucide-react';
import { apiFetch } from '../api';
import './DiseaseId.css';

const DiseaseId = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isScanning, setIsScanning] = useState(false);
  const [result, setResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');

  const fileInputRef = useRef(null);

  const handleFileSelect = (e) => {
    const file = e.target.files[0];

    if (file) {
      validateAndSetFile(file);
    }

    if (e.target) {
      e.target.value = '';
    }
  };

  const validateAndSetFile = (file) => {
    if (!file) return;

    if (!file.type.startsWith('image/')) {
      setErrorMsg(
        'Please upload a clear plant leaf image (JPG, PNG, WEBP).'
      );
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setErrorMsg(
        'File size exceeds 10MB limit. Please upload a smaller leaf image.'
      );
      return;
    }

    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setResult(null);
    setErrorMsg('');
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();

    const file = e.dataTransfer.files[0];

    validateAndSetFile(file);
  };

  const handleScan = async () => {
    if (!selectedFile) return;

    setIsScanning(true);
    setErrorMsg('');
    setResult(null);

    try {
      const formData = new FormData();

      formData.append('image', selectedFile);

      const response = await apiFetch(
        '/api/disease-detection',
        {
          method: 'POST',
          body: formData
        }
      );

      const data = await response.json();

      if (response.ok && data.success) {
        setResult(data);
      } else {
        if (data.status === 'low_confidence') {
          setResult(data);
        } else if (
          data.status === 'invalid_image' ||
          data.message
        ) {
          setErrorMsg(
            data.message ||
            'Please upload a clear plant leaf image.'
          );
        } else {
          setErrorMsg(
            data.error ||
            'Disease detection failed. Please try again.'
          );
        }
      }
    } catch (err) {
      console.error(
        'Disease detection upload error:',
        err
      );

      setErrorMsg(
        'Failed to connect to AI backend service. Make sure backend app is running at http://127.0.0.1:5000'
      );
    } finally {
      setIsScanning(false);
    }
  };

  const clearSelection = () => {
    setSelectedFile(null);
    setPreviewUrl(null);
    setResult(null);
    setErrorMsg('');

    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleUploadNew = () => {
    clearSelection();

    setTimeout(() => {
      fileInputRef.current?.click();
    }, 50);
  };

  return (
    <div className="disease-id animate-fade-in">

      {/* Hidden file input */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileSelect}
        accept="image/*"
        style={{ display: 'none' }}
      />

      {/* Page Header */}
      <header className="page-header">

        <h1 className="page-title text-gradient font-bold">
          Plant Leaf Disease AI Diagnosis
        </h1>

        <p className="page-subtitle">
          Upload a clear crop leaf photo. Our U-Net model
          segments the leaf tissue and ResNet-18 assesses
          disease conditions with actionable treatment
          solutions.
        </p>

      </header>


      {/* Main Disease Container */}
      <div className="disease-container grid">

        {/* Upload Section */}
        <div className="glass-card upload-section">

          {!previewUrl ? (

            <div
              className="dropzone"
              onDragOver={handleDragOver}
              onDrop={handleDrop}
              onClick={() =>
                fileInputRef.current?.click()
              }
            >

              <div className="dropzone-content">

                <div className="upload-icon-wrapper">
                  <UploadCloud
                    size={48}
                    className="upload-icon"
                  />
                </div>

                <h3>
                  Drag & Drop leaf photo here
                </h3>

                <p>
                  or click to browse from device
                </p>

                <span className="file-hint">
                  Supports JPG, PNG, WEBP (Max 10MB)
                </span>

              </div>

            </div>

          ) : (

            <div className="preview-container">

              <div className="image-wrapper">

                <img
                  src={previewUrl}
                  alt="Crop Leaf"
                  className={`preview-image ${
                    isScanning ? 'scanning' : ''
                  }`}
                />

                {isScanning && (
                  <div className="scan-line"></div>
                )}

              </div>


              <div className="preview-actions flex flex-wrap gap-2">

                <button
                  className="btn-secondary"
                  onClick={handleUploadNew}
                  disabled={isScanning}
                >
                  Change Leaf Image
                </button>

                <button
                  className="btn-secondary"
                  onClick={clearSelection}
                  disabled={isScanning}
                >
                  Remove
                </button>

                <button
                  className="btn-primary"
                  onClick={handleScan}
                  disabled={isScanning}
                >

                  {isScanning ? (

                    <span className="flex items-center gap-2">
                      <div className="spinner"></div>
                      Analyzing Leaf Tissue...
                    </span>

                  ) : (

                    <span className="flex items-center gap-2">
                      <Bug size={20} />
                      Run AI Diagnosis
                    </span>

                  )}

                </button>

              </div>

            </div>

          )}

        </div>


        {/* Results Container */}
        <div className="result-section">

          {errorMsg && (

            <div className="error-alert-box mb-4">

              <AlertCircle
                size={20}
                className="flex-shrink-0"
              />

              <span>
                {errorMsg}
              </span>

            </div>

          )}


          {result?.status === 'low_confidence' && (

            <div className="glass-card warning-alert-box mb-4">

              <AlertTriangle
                size={24}
                color="#d97706"
                className="flex-shrink-0"
              />

              <div>

                <h4 className="font-bold text-amber-800">
                  Uncertain Prediction
                </h4>

                <p className="text-sm text-amber-700">
                  {result.message ||
                    'Unable to confidently identify the disease. Please upload a clearer image of the affected leaf.'}
                </p>

                {result.confidence_pct && (

                  <p className="text-xs text-amber-600 mt-1">
                    Model confidence: {result.confidence_pct}%
                    {' '}
                    (Threshold:{' '}
                    {(result.confidence_threshold * 100).toFixed(0)}%)
                  </p>

                )}

              </div>

            </div>

          )}


          {result && result.success ? (

            <DiseaseResultCard
              result={result}
              originalPreviewUrl={previewUrl}
              onUploadNewImage={handleUploadNew}
            />

          ) : (

            !result &&
            !errorMsg && (

              <div className="glass-card empty-state">

                <ImageIcon
                  size={64}
                  className="empty-icon"
                />

                <h3>
                  Awaiting Leaf Image
                </h3>

                <p>
                  Upload a photo of an affected plant leaf
                  to segment the region and diagnose diseases.
                </p>

              </div>

            )

          )}

        </div>

      </div>

    </div>
  );
};

export default DiseaseId;