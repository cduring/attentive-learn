# Eye Tracking Quiz Application

A React-based quiz application with integrated eye tracking capabilities using Python, OpenCV, and MediaPipe. The app monitors user attention during quiz sessions by tracking eye movements in real-time.

## 🚀 Features

- **Interactive Quiz Interface**: Modern React-based quiz with multiple question types
- **Real-time Eye Tracking**: Live camera feed with eye detection
- **Attention Monitoring**: Real-time attention score and confidence metrics
- **Responsive Design**: Works on desktop and mobile devices
- **Data Logging**: Tracks attention patterns and exports to CSV

## 🏗️ Architecture

```
┌─────────────────┐    HTTP/WebSocket    ┌─────────────────┐
│   React Frontend │ ←──────────────────→ │  Python Backend │
│                 │                      │                 │
│ • Quiz Interface│                      │ • Eye Detection │
│ • Camera Modal  │                      │ • Video Stream  │
│ • Attention UI  │                      │ • Data Logging  │
└─────────────────┘                      └─────────────────┘
```

## 📋 Prerequisites

- **Python 3.8+** with pip
- **Node.js 16+** with npm
- **Webcam** for eye tracking
- **Modern browser** with camera permissions

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd ignition-proj
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

## 🚀 Running the Application

### 1. Start the Backend Server

```bash
cd backend

# Option 1: Use the startup script (recommended)
python start_server.py

# Option 2: Run directly
python app.py
```

The backend server will start on `http://localhost:6000`

### 2. Start the Frontend

```bash
cd frontend

# Start the React development server
npm start
```

The frontend will open at `http://localhost:3000`

### 3. Start the Quiz Data Server

```bash
cd frontend

# In a new terminal, start the JSON server for quiz questions
npm run server
```

This will start the quiz data server on `http://localhost:8000`

## 📱 Using the Application

1. **Start the Quiz**: Click "Let's Start" on the start screen
2. **Open Camera Monitor**: Click "📹 Open Attention Monitor" button
3. **Grant Camera Permissions**: Allow camera access when prompted
4. **Take the Quiz**: Answer questions while the system monitors your attention
5. **Monitor Attention**: View real-time attention metrics in the camera modal

## 🔧 API Endpoints

| Endpoint              | Method | Description                   |
| --------------------- | ------ | ----------------------------- |
| `/api/start-tracking` | POST   | Start eye tracking            |
| `/api/stop-tracking`  | POST   | Stop eye tracking             |
| `/api/attention-data` | GET    | Get current attention metrics |
| `/api/status`         | GET    | Get tracking status           |
| `/video-feed`         | GET    | Stream camera feed            |
| `/api/health`         | GET    | Health check                  |

## 📊 Attention Metrics

The system tracks several key metrics:

- **Eyes Detected**: Boolean indicating if eyes are visible
- **Confidence**: Detection confidence score (0.0 - 1.0)
- **Attention Score**: Percentage-based attention rating
- **Tracking Status**: Whether monitoring is active

## 🎯 Eye Tracking Features

- **Real-time Detection**: Uses MediaPipe for accurate eye detection
- **Supervision Integration**: Enhanced detection with Supervision library
- **Performance Optimization**: Efficient frame processing at ~30 FPS
- **Error Handling**: Graceful fallbacks for detection failures

## 🐛 Troubleshooting

### Common Issues

1. **Camera Not Working**

   - Ensure camera permissions are granted
   - Check if another application is using the camera
   - Verify webcam is properly connected

2. **Backend Connection Failed**

   - Ensure backend server is running on port 5000
   - Check firewall settings
   - Verify CORS configuration

3. **Dependencies Installation Failed**
   - Update pip: `pip install --upgrade pip`
   - Use virtual environment
   - Check Python version compatibility

### Debug Mode

Enable debug logging by setting environment variables:

```bash
export FLASK_DEBUG=1
export FLASK_ENV=development
```

## 📁 Project Structure

```
ignition-proj/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── start_server.py        # Server startup script
│   ├── enhanced_eye_monitor.py # Eye tracking core
│   ├── eye_detector.py        # Basic eye detection
│   ├── data_logger.py         # Data logging utilities
│   ├── requirements.txt       # Python dependencies
│   └── venv/                  # Virtual environment
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── CameraModal.js # Camera modal component
│   │   │   └── CameraModal.css # Modal styles
│   │   ├── App.js             # Main app component
│   │   └── index.css          # Global styles
│   ├── package.json           # Node.js dependencies
│   └── public/                # Static assets
└── README.md                  # This file
```

## 🔒 Security Considerations

- Camera access requires explicit user permission
- No video data is stored permanently
- All communication is local (localhost)
- Eye tracking data is logged locally only

## 🚀 Deployment

### Production Setup

1. **Backend**: Use Gunicorn or uWSGI with a reverse proxy
2. **Frontend**: Build with `npm run build` and serve static files
3. **HTTPS**: Enable SSL for production use
4. **Environment Variables**: Configure production settings

### Docker Deployment

```dockerfile
# Backend Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **MediaPipe**: Eye detection and tracking
- **OpenCV**: Computer vision capabilities
- **Supervision**: Enhanced detection algorithms
- **React**: Frontend framework
- **Flask**: Backend API framework

## 📞 Support

For issues and questions:

1. Check the troubleshooting section
2. Review existing GitHub issues
3. Create a new issue with detailed information
4. Include system information and error logs

---

**Happy Eye Tracking! 👁️📊**
