# Student Results Prediction - SageMaker API

A complete machine learning pipeline for predicting student exam scores using **XGBoost**, **AWS SageMaker Serverless Inference**, and deployed with **CDK** via **GitHub Actions CI/CD**.

## 🏗️ **Architecture**

```
┌─────────────────┐    ┌──────────────┐    ┌─────────────────────┐    ┌──────────────────┐
│   API Gateway   │───▶│   Lambda     │───▶│  SageMaker         │───▶│    XGBoost       │
│   (REST API)    │    │  (Proxy)     │    │  Serverless        │    │    Model         │
└─────────────────┘    └──────────────┘    └─────────────────────┘    └──────────────────┘
         │                                           │                          │
         ▼                                           ▼                          ▼
    Public HTTP                               Custom Docker                 Trained with
    Endpoint                                 Container (ECR)                   Optuna
```

## 📁 **Project Structure**

```
student-results-prediction-sagemaker-api/
├── 🤖 ML Pipeline
│   ├── train_model.py                    # XGBoost training with Optuna
│   ├── create_compatible_model.py        # Model compatibility utils  
│   └── data/StudentPerformanceFactors.csv
├── 🚀 AWS Infrastructure (CDK)
│   ├── aws/app.py                        # Main SageMaker stack
│   ├── aws/bootstrap.py                  # GitHub Actions IAM role
│   ├── aws/deploy_bootstrap.py           # Bootstrap deployment helper
│   └── aws/docker/                       # Custom container
│       ├── Dockerfile                    # Python 3.12 + XGBoost 3.0.5
│       ├── app.py                       # Flask serving app
│       └── src/inference.py             # Model inference logic
├── ⚙️  CI/CD Pipeline
│   └── .github/workflows/main.yml        # GitHub Actions workflow
└── 📋 Documentation
    ├── README.md                         # This file
    └── .github/copilot-instructions.md   # AI agent guidance
```

## 🚀 **Quick Start**

### **1. Local Development**
```bash
# Train the model locally
python train_model.py

# Test inference locally
cd aws/docker && python app.py
```

### **2. Deploy via CI/CD** (Recommended)
```bash
# 1. Deploy bootstrap IAM role (one-time)
cd aws && python deploy_bootstrap.py

# 2. Add role ARN to GitHub secrets as 'AWS_ROLE_ARN'
# 3. Push to GitHub - automatic deployment via Actions
git push origin main
```

### **3. Manual Deployment** (Alternative)
```bash
cd aws
cdk deploy SageMakerEndpointStack
```

## 🎯 **Key Features**

### **🤖 ML Model**
- **XGBoost 3.0.5** - Latest version with performance improvements
- **Optuna Hyperparameter Optimization** - 100 trials for best parameters
- **Categorical Encoding** - Robust LabelEncoder for 13 categorical features
- **Comprehensive Metrics** - R², RMSE, MAE evaluation

### **☁️ AWS Infrastructure**
- **SageMaker Serverless Inference** - Pay-per-request, auto-scaling
- **Custom Docker Container** - Full control over dependencies
- **API Gateway + Lambda** - Public HTTP API with CORS support
- **CDK Infrastructure as Code** - Version-controlled AWS resources

### **🔄 DevOps Pipeline**
- **GitHub Actions CI/CD** - Automated training and deployment
- **OIDC Authentication** - Secure, keyless AWS access
- **Bootstrap Architecture** - Solves chicken-and-egg IAM problem
- **Manual Workflow Triggers** - Control when to retrain/deploy

## 🔧 **Development Workflow**

### **Model Updates:**
1. Modify `train_model.py`
2. Push to GitHub
3. Trigger "Train and Deploy Model" workflow
4. New model automatically deployed

### **Infrastructure Changes:**
1. Modify `aws/app.py`
2. Push to GitHub  
3. CDK automatically updates stack

### **Container Updates:**
1. Modify `aws/docker/`
2. Push to GitHub
3. New container built and deployed

## 📊 **API Usage**

### **Endpoint:**
```
POST https://{api-id}.execute-api.{region}.amazonaws.com/score/predict-student-score
```

### **Request Format:**
```json
{
  "features": {
    "Hours_Studied": 23,
    "Attendance": 84,
    "Parental_Involvement": "Low",
    "Access_to_Resources": "High",
    "Extracurricular_Activities": "No",
    "Sleep_Hours": 7,
    "Previous_Scores": 73,
    "Motivation_Level": "Low",
    "Internet_Access": "Yes",
    "Tutoring_Sessions": 0,
    "Family_Income": "Low",
    "Teacher_Quality": "Medium", 
    "School_Type": "Public",
    "Peer_Influence": "Positive",
    "Physical_Activity": 3,
    "Learning_Disabilities": "No",
    "Parental_Education_Level": "High School",
    "Distance_from_Home": "Near",
    "Gender": "Male"
  }
}
```

### **Response:**
```json
{
  "predictions": [67.2]
}
```

## 🔒 **Security & Best Practices**

- ✅ **IAM Least Privilege** - Scoped roles for each service
- ✅ **OIDC Authentication** - No AWS keys in GitHub

---

**🎓 Predicting student success with modern ML and cloud architecture!**