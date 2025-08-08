
import os
import sys
import json
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required modules can be imported"""
    print(" Testing imports...")
    
    try:
        from model.log_parser import LogParser
        print(" LogParser imported successfully")
    except ImportError as e:
        print(f" Failed to import LogParser: {e}")
        return False
    
    try:
        from model.anomaly_detector import AnomalyDetector
        print("AnomalyDetector imported successfully")
    except ImportError as e:
        print(f"Failed to import AnomalyDetector: {e}")
        return False
    
    try:
        from model.models import db, User, LogFile, AnomalyResult
        print(" Database models imported successfully")
    except ImportError as e:
        print(f" Failed to import database models: {e}")
        return False
    
    return True

def test_log_parser():
    """Test the log parser with sample data"""
    print("\n Testing log parser...")
    
    try:
        from model.log_parser import LogParser
        
        # Create a sample log file
        sample_log = """2023-01-01 10:00:00 INFO [main] Application started
2023-01-01 10:00:01 INFO [main] Database connection established
2023-01-01 10:00:02 ERROR [main] Failed to connect to external service
2023-01-01 10:00:03 WARN [main] Retrying connection...
2023-01-01 10:00:04 INFO [main] Connection restored"""
        
        with open('test_sample.log', 'w') as f:
            f.write(sample_log)
        
        # Test parsing
        parser = LogParser()
        parsed_logs = parser.parse_file('test_sample.log')
        
        print(f"Parsed {len(parsed_logs)} log entries")
        
        # Clean up
        os.remove('test_sample.log')
        
        return True
        
    except Exception as e:
        print(f" Log parser test failed: {e}")
        return False

def test_anomaly_detector():
    """Test the anomaly detector with sample data"""
    print("\nTesting anomaly detector...")
    
    try:
        from model.anomaly_detector import AnomalyDetector
        
        # Create sample parsed logs
        sample_parsed_logs = [
            {
                'line_number': 1,
                'raw_log': '2023-01-01 10:00:00 INFO Application started',
                'timestamp': '2023-01-01 10:00:00',
                'log_level': 'INFO',
                'component': 'main',
                'message': 'Application started',
                'template_id': 1,
                'template': 'Application started',
                'parameters': [],
                'cluster_id': 1,
                'cluster_size': 1
            },
            {
                'line_number': 2,
                'raw_log': '2023-01-01 10:00:01 ERROR Failed to connect',
                'timestamp': '2023-01-01 10:00:01',
                'log_level': 'ERROR',
                'component': 'main',
                'message': 'Failed to connect',
                'template_id': 2,
                'template': 'Failed to connect',
                'parameters': [],
                'cluster_id': 2,
                'cluster_size': 1
            }
        ]
        
        # Test anomaly detection
        detector = AnomalyDetector()
        anomalies = detector.detect_anomalies(sample_parsed_logs)
        
        print(f"Detected {len(anomalies)} anomalies")
        
        return True
        
    except Exception as e:
        print(f" Anomaly detector test failed: {e}")
        return False

def test_database():
    """Test database operations"""
    print("\n Testing database...")
    
    try:
        from flask import Flask
        from model.models import db, User, LogFile, AnomalyResult
        
        # Create test app
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        db.init_app(app)
        
        with app.app_context():
            # Create tables
            db.create_all()
            
            # Test user creation
            user = User(
                name='Test User',
                email='test@example.com',
                password_hash='test_hash'
            )
            db.session.add(user)
            db.session.commit()
            
            print(f"Created user: {user.name}")
            
            # Test log file creation
            log_file = LogFile(
                filename='test.log',
                file_path='/tmp/test.log',
                user_id=user.id
            )
            db.session.add(log_file)
            db.session.commit()
            
            print(f"Created log file: {log_file.filename}")
            
            # Clean up
            db.session.delete(log_file)
            db.session.delete(user)
            db.session.commit()
            
        # Remove test database
        if os.path.exists('test.db'):
            os.remove('test.db')
            
        return True
        
    except Exception as e:
        print(f"Database test failed: {e}")
        return False

def test_sample_data():
    """Test with actual sample data"""
    print("\n🔍 Testing with sample data...")
    
    try:
        # Check if sample data exists
        sample_file = 'DATA/sample_system_logs.log'
        if not os.path.exists(sample_file):
            print("  Sample data not found, skipping test")
            return True
        
        from model.log_parser import LogParser
        from model.anomaly_detector import AnomalyDetector
        
        # Parse sample data
        parser = LogParser()
        parsed_logs = parser.parse_file(sample_file)
        
        print(f"Parsed {len(parsed_logs)} log entries from sample data")
        
        # Detect anomalies
        detector = AnomalyDetector()
        anomalies = detector.detect_anomalies(parsed_logs)
        
        print(f"Detected {len(anomalies)} anomalies in sample data")
        
        return True
        
    except Exception as e:
        print(f"Sample data test failed: {e}")
        return False

def main():
    """Run all tests"""
    print(" Starting LogGuard AI System Tests")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Log Parser Test", test_log_parser),
        ("Anomaly Detector Test", test_anomaly_detector),
        ("Database Test", test_database),
        ("Sample Data Test", test_sample_data)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n Running {test_name}...")
        if test_func():
            passed += 1
            print(f"{test_name} passed")
        else:
            print(f"{test_name} failed")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print(" All tests passed! System is ready to run.")
        print("\n To start the application:")
        print("   python app.py")
        print("   Then visit: http://localhost:5000")
    else:
        print(" Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main()) 