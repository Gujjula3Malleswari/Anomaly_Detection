# LogGuard AI - Advanced Log Anomaly Detection System

## 🚀 Overview

LogGuard AI is a comprehensive AI-powered log anomaly detection system designed to identify security threats and operational anomalies in large-scale IT systems. The system uses advanced machine learning algorithms including LSTM neural networks, Drain3 log parsing, and statistical analysis to provide real-time anomaly detection.

## ✨ Features

- **AI-Powered Detection**: Advanced machine learning algorithms including LSTM neural networks
- **Multi-Format Support**: Handles Hadoop, HDFS, Windows, BGL, HPC, and Thunderbird logs
- **Real-Time Processing**: Process massive volumes of log data with instant alerts
- **Smart Parsing**: Drain3 log parser with template mining and parameter extraction
- **Beautiful Web Interface**: Modern, responsive UI with interactive dashboards
- **User Authentication**: Secure login/signup system with SQLite database
- **Comprehensive Analytics**: Detailed anomaly reports with confidence scores and severity levels

## 🛠️ Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login with password hashing
- **Log Parsing**: Drain3 for template mining
- **Machine Learning**: TensorFlow LSTM, scikit-learn
- **Frontend**: Bootstrap 5, Chart.js, Font Awesome
- **Data Processing**: Pandas, NumPy

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd FinalTerralogic
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📁 Project Structure

```
FinalTerralogic/
├── app.py                 # Main Flask application
├── models.py              # Database models
├── log_parser.py          # Drain3 log parsing implementation
├── anomaly_detector.py    # AI anomaly detection algorithms
├── drain3.ini            # Drain3 configuration
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── DATA/                # Sample log files
│   ├── combined_logs.log
│   ├── Hadoop_2k.log
│   ├── HDFS_2k.log
│   ├── BGL_2k.log
│   ├── HPC_2k.log
│   ├── Thunderbird_2k.log
│   └── Windows_2k.log
├── templates/           # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html
│   └── results.html
└── uploads/            # Uploaded log files (created automatically)
```

## 🎯 How It Works

### 1. Log Parsing (Drain3)
- Upload log files through the web interface
- Drain3 automatically extracts log templates and parameters
- Converts unstructured logs into structured format

### 2. Anomaly Detection
The system uses multiple detection methods:

- **Template-based**: Identifies rare log templates
- **Frequency-based**: Detects burst patterns and unusual frequencies
- **Sequence-based (LSTM)**: Uses neural networks for sequence anomaly detection
- **Statistical**: Isolation Forest for statistical outlier detection

### 3. Results & Analytics
- Detailed anomaly reports with confidence scores
- Interactive visualizations and charts
- Severity classification (High/Medium/Low)
- Actionable recommendations

## 🔧 Configuration

### Drain3 Configuration (`drain3.ini`)
```ini
[CONFIG]
sim_th = 0.4          # Similarity threshold
depth = 4             # Tree depth
max_children = 100    # Maximum children per node
max_clusters = 1000   # Maximum clusters
profiling_enabled = false
persistence_handler = file
file_path = templates.json
log_level = INFO
```

### Flask Configuration
- Database: SQLite (`anomaly_detection.db`)
- Upload folder: `uploads/`
- Maximum file size: 16MB
- Secret key: Configure in `app.py`

## 📊 Sample Data

The project includes sample log files in the `DATA/` directory:
- **Hadoop logs**: MapReduce and YARN application logs
- **HDFS logs**: Distributed file system logs
- **BGL logs**: BlueGene/L supercomputer logs
- **HPC logs**: High-performance computing logs
- **Thunderbird logs**: Email system logs
- **Windows logs**: System event logs

## 🎨 Web Interface

### Landing Page
- Hero section with feature highlights
- Technology stack overview
- How it works explanation

### Authentication
- User registration and login
- Secure password hashing
- Session management

### Dashboard
- File upload interface
- Real-time statistics
- Recent files and results
- Quick tips and guidance

### Results Page
- Detailed anomaly analysis
- Interactive charts and visualizations
- Anomaly type and severity distribution
- Actionable recommendations

## 🔒 Security Features

- Password hashing with Werkzeug
- SQL injection protection with SQLAlchemy
- File upload validation
- User session management
- Access control for user-specific data

## 📈 Performance

- Supports files up to 16MB
- Real-time processing with progress indicators
- Efficient database queries
- Optimized machine learning models

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Errors**: Delete `anomaly_detection.db` and restart
   ```bash
   rm anomaly_detection.db
   python app.py
   ```

3. **Upload Issues**: Check file permissions and size limits

4. **Memory Issues**: Reduce batch size in LSTM model for large files

### Log Files
- Check console output for detailed error messages
- Database logs are stored in `anomaly_detection.db`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is created for educational and research purposes.

## 🙏 Acknowledgments

- Drain3: Log parsing and template mining
- TensorFlow: Deep learning framework
- Flask: Web framework
- Bootstrap: UI framework
- Chart.js: Data visualization

## 📞 Support

For questions or issues:
1. Check the troubleshooting section
2. Review the code comments
3. Create an issue in the repository

---

**LogGuard AI** - Protecting your infrastructure with AI-powered anomaly detection! 🛡️ 