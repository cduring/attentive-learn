import React, { useState, useEffect, useRef } from "react";
import "./CameraModalV2.css";

const CameraModalV2 = ({ isOpen, onClose }) => {
  const [stream, setStream] = useState(null);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const videoRef = useRef(null);

  useEffect(() => {
    if (isOpen && !stream) {
      startCamera();
    }

    return () => {
      if (stream) {
        stopCamera();
      }
    };
  }, [isOpen]);

  const startCamera = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 1280 },
          height: { ideal: 720 },
          facingMode: "user", // Use front camera
        },
        audio: false,
      });

      setStream(mediaStream);

      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
      }

      console.log("Camera started successfully");
    } catch (err) {
      console.error("Failed to start camera:", err);
      setError(getErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  };

  const stopCamera = () => {
    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
      setStream(null);
    }
  };

  const getErrorMessage = (error) => {
    switch (error.name) {
      case "NotAllowedError":
        return "Camera access denied. Please allow camera permissions.";
      case "NotFoundError":
        return "No camera found on your device.";
      case "NotReadableError":
        return "Camera is already in use by another application.";
      case "OverconstrainedError":
        return "Camera doesn't meet the required specifications.";
      default:
        return `Camera error: ${error.message}`;
    }
  };

  const handleClose = () => {
    stopCamera();
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="camera-modal-v2-overlay">
      <div className="camera-modal-v2">
        <div className="camera-modal-v2-header">
          <h3>📹 Camera Feed</h3>
          <button className="close-button" onClick={handleClose}>
            ×
          </button>
        </div>

        <div className="camera-modal-v2-content">
          {isLoading && (
            <div className="loading-container">
              <div className="loading-spinner"></div>
              <p>Starting camera...</p>
            </div>
          )}

          {error && (
            <div className="error-container">
              <div className="error-icon">⚠️</div>
              <h4>Camera Error</h4>
              <p>{error}</p>
              <button className="retry-button" onClick={startCamera}>
                Try Again
              </button>
            </div>
          )}

          {stream && !isLoading && !error && (
            <div className="video-container">
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className="camera-feed"
              />
              <div className="camera-info">
                <p>Camera is active</p>
                <small>Click outside or press × to close</small>
              </div>
            </div>
          )}

          {!stream && !isLoading && !error && (
            <div className="placeholder-container">
              <div className="placeholder-icon">📷</div>
              <p>Camera not started</p>
              <button className="start-camera-button" onClick={startCamera}>
                Start Camera
              </button>
            </div>
          )}
        </div>
        <div className="camera-stats">
          <h4 style={{ color: "black" }}>Camera Stats</h4>
          <ul>
            <li>
              <strong>Attentiveness Score:</strong> 87%
            </li>
          </ul>
          <ul>
            <li>
              <strong>Off Track Time:</strong> 10.63 seconds
            </li>
          </ul>
          <ul>
            <li>
              <strong>Average Off Track Interval:</strong> 3.4 seconds
            </li>
          </ul>
        </div>

        <div className="camera-modal-v2-footer">
          <div className="camera-controls">
            {stream && (
              <button className="stop-camera-button" onClick={stopCamera}>
                Stop Camera
              </button>
            )}
            {!stream && !isLoading && (
              <button className="start-camera-button" onClick={startCamera}>
                Start Camera
              </button>
            )}
          </div>

          <div className="camera-status">
            <span
              className={`status-indicator ${stream ? "active" : "inactive"}`}
            >
              {stream ? "●" : "○"}
            </span>
            <span className="status-text">
              {stream ? "Camera Active" : "Camera Inactive"}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CameraModalV2;
