# SURAKSHAnet - Ayushman Bharat Fraud Detection System

A production-ready AI-powered healthcare fraud detection system with **blockchain-anchored audit trail** and **quantum-inspired anomaly detection** that identifies billing anomalies, up-coding, ghost billing, and suspicious claim patterns.

**SURAKSHAnet** (सुरक्षा नेट) - Protection Network for Ayushman Bharat PM-JAY

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 14+
- npm or yarn

### Installation & Running

**1. Install Backend Dependencies**
```bash
pip install -r requirements.txt
```

**2. Install Frontend Dependencies**
```bash
cd frontend
npm install
cd ..
```

**3. Generate Demo Data**
```bash
python scripts/generate_demo_data.py
```

**4. Start Backend (Terminal 1)**
```bash
# Windows PowerShell
$env:PYTHONPATH="$PWD"
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Linux/Mac
export PYTHONPATH=$PWD
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**5. Start Frontend (Terminal 2)**
```bash
cd frontend
npm start
```

**6. Access Application**
- Frontend Dashboard: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

---

## 🔄 System Flow

```
Hospital Data (CSV)
        ↓
Database (SQLite) - Store & Validate
        ↓
AI Model + Rules - Analyze Patterns (Classical + Quantum)
        ↓
Fraud Detection - Identify Fraud Types
        ↓
Risk Score - Calculate Risk (0-100)
        ↓
Blockchain Audit - Immutable Logging
        ↓
Alerts + Reports - Generate Insights
        ↓
Dashboard - Visualize Results
```

---

## ✨ Features

### Core Features
- **Flexible CSV Upload**: Accepts any CSV format with automatic column detection
- **Multi-Model ML Detection**: Isolation Forest, LOF, and Statistical Analysis
- **Explainable AI**: Clear reasoning for each fraud flag
- **Hospital Risk Profiling**: Track and rank healthcare providers
- **Real-time Alerts**: Instant fraud notifications
- **Pattern Clustering**: Group similar fraud behaviors
- **Interactive Dashboard**: Modern React UI with real-time metrics
- **LLM-Powered Reports**: AI-generated fraud analysis
- **Indian Currency Format**: Crores and Lakhs display
- **Automatic Analysis**: Upload triggers instant fraud detection

### Advanced Features (Blockchain-Enhanced Version)
- **🔗 Blockchain Audit Trail**: SHA-256 cryptographic hashing with Proof-of-Work
- **⚛️ Quantum-Inspired Detection**: 4 quantum algorithms for enhanced accuracy
- **🔐 Immutable Logging**: Tamper-proof audit records
- **✅ Chain Verification**: Real-time integrity checking
- **📊 Hybrid ML**: 60% Classical + 40% Quantum detection

---

## 🏗️ Tech Stack

- **Backend**: Python 3.9+, FastAPI, SQLAlchemy
- **ML**: Scikit-learn, Pandas, NumPy
- **Blockchain**: Custom implementation with SHA-256 & Proof-of-Work
- **Quantum**: Quantum-inspired algorithms (amplitude amplification, entanglement, interference, tunneling)
- **Database**: SQLite
- **Frontend**: React, Recharts
- **LLM**: OpenAI API (optional, fallback available)

---

## 📡 API Endpoints

### Standard Endpoints
- `POST /api/ingest-data` - Upload claims data (CSV)
- `GET /api/claims` - Retrieve claims with filters
- `GET /api/anomalies?min_score=0.7` - Get detected anomalies
- `POST /api/fraud-detection` - Run fraud analysis
- `GET /api/risk-report` - Generate LLM risk assessment
- `GET /api/dashboard-metrics` - Dashboard statistics
- `GET /api/hospital-risk-profile` - Hospital rankings
- `GET /api/fraud-alerts` - Get active alerts

### Blockchain Endpoints (Advanced)
- `GET /api/blockchain-stats` - Blockchain statistics
- `GET /api/blockchain-verify` - Verify chain integrity
- `GET /api/blockchain-audit` - View audit trail
- `GET /api/claim-audit-history/{claim_id}` - Claim history

---

## 🧪 Testing

### Quick Verification
```bash
# Check backend health
curl http://localhost:8000/

# Verify blockchain
curl http://localhost:8000/api/blockchain-verify

# Get metrics
curl http://localhost:8000/api/dashboard-metrics
```

### Visual Confirmation
Open http://localhost:3000 - Look for purple **"Blockchain-Enhanced"** badge!

---

## 📁 Project Structure

```
ayushman-bharat-fraud-detection/
├── backend/
│   ├── main.py                          # FastAPI application
│   ├── routes/
│   │   ├── fraud.py                     # Fraud detection APIs
│   │   └── claims.py                    # Claims management
│   ├── services/
│   │   ├── fraud_analysis.py            # ML pipeline orchestration
│   │   ├── blockchain_audit.py          # Blockchain implementation
│   │   ├── data_ingestion.py            # Data validation
│   │   └── llm_service.py               # LLM report generation
│   └── database/
│       └── models.py                    # SQLAlchemy models
├── ml/
│   ├── anomaly_model.py                 # Classical ML (Isolation Forest, LOF)
│   ├── quantum_anomaly.py               # Quantum-inspired detection
│   ├── fraud_detector.py                # Rule-based fraud detection
│   ├── risk_scorer.py                   # Risk scoring algorithm
│   └── feature_engineering.py           # Feature extraction
├── frontend/
│   └── src/
│       ├── App.js                       # Main React app
│       ├── pages/
│       │   ├── Dashboard.js             # Overview dashboard
│       │   ├── ClaimsExplorer.js        # Claims table
│       │   ├── FraudAlerts.js           # Alerts panel
│       │   └── Reports.js               # Reports page
│       └── services/
│           └── api.js                   # API client
├── data/
│   └── mock_claims.csv                  # Demo dataset (10,000 claims)
├── scripts/
│   └── generate_demo_data.py            # Data generator
├── requirements.txt                     # Python dependencies
└── README.md                            # This file
```

---

## ⚙️ Configuration

### Optional: Environment Variables

Create `.env` file in project root:

```env
OPENAI_API_KEY=your_key_here              # Optional: For LLM reports
DATABASE_URL=sqlite:///./fraud_detection.db
LOG_LEVEL=INFO
```

### Toggle Features

Edit `backend/services/fraud_analysis.py`:

```python
class FraudAnalysisService:
    def __init__(self):
        self.use_quantum = True      # Enable/disable quantum detection
        self.use_blockchain = True   # Enable/disable blockchain audit
```

---

## 🎯 Usage Workflow

1. **Start Application** (see Quick Start above)
2. **Upload Data**: Data is already loaded (10,000 claims)
3. **Run Analysis**: Click "Run Fraud Analysis" on dashboard
4. **View Results**:
   - Dashboard: Overview metrics with charts
   - Claims Explorer: Searchable claims table
   - Fraud Alerts: Real-time alerts
   - Reports: LLM-generated analysis
5. **Verify Blockchain**: Check blockchain badge on dashboard

---

## 🔬 Advanced Features Explained

### Blockchain Audit Trail
- **SHA-256 Hashing**: Cryptographic security
- **Proof-of-Work**: Mining with difficulty 2
- **Immutable Logging**: Tamper-proof records
- **Chain Verification**: Real-time integrity checks
- **Per-Claim History**: Complete audit trail

### Quantum-Inspired Detection
- **Amplitude Amplification**: Grover-inspired anomaly enhancement
- **Entanglement Detection**: Feature correlation analysis
- **Interference Patterns**: Phase-based anomaly detection
- **Tunneling Probability**: Barrier penetration analysis
- **Hybrid Approach**: 60% classical + 40% quantum

---

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.9+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check port availability
netstat -an | findstr :8000  # Windows
lsof -i :8000                # Linux/Mac
```

### Frontend won't start
```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

### Blockchain not showing
- Check backend logs for "Genesis block created"
- Verify: `curl http://localhost:8000/api/blockchain-stats`
- Clear browser cache (Ctrl+Shift+R)

---

## 📊 Current Status

- **Backend**: Running on port 8000
- **Frontend**: Running on port 3000
- **Database**: 10,000 claims analyzed
- **Blockchain**: 10,000+ blocks created
- **Quantum Detection**: Active with 4 algorithms
- **Version**: Blockchain-Enhanced

---

## 🤝 Contributing

This is a production-ready demonstration project. Feel free to:
- Fork and modify
- Add new fraud detection rules
- Enhance ML models
- Improve UI/UX
- Add new features

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🎉 Acknowledgments

Built for Ayushman Bharat healthcare fraud detection with:
- Classical ML (Scikit-learn)
- Quantum-inspired algorithms
- Blockchain technology
- Modern web stack (FastAPI + React)

---

## 📞 Support

For issues or questions:
1. Check backend logs (terminal running uvicorn)
2. Check frontend logs (browser console F12)
3. Verify API: http://localhost:8000/docs
4. Test blockchain: `curl http://localhost:8000/api/blockchain-verify`

---

**Status**: ✅ Fully Operational with Blockchain & Quantum Features Active!
