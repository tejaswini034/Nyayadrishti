import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import os

def create_models():
    """Create and save simple pre-trained models."""
    model_dir = "models"
    os.makedirs(model_dir, exist_ok=True)
    
    # Generate synthetic training data
    np.random.seed(42)
    n_samples = 1000
    
    # Features: [case_type, num_hearings, complexity, judge_id, month, day_of_week]
    X = np.random.rand(n_samples, 6)
    
    # Target: disposal days (180 ± 90 days)
    y = 180 + np.random.randn(n_samples) * 90
    y = np.clip(y, 30, 1000)  # Clamp between 30-1000 days
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Train simple model
    model = RandomForestRegressor(
        n_estimators=50,
        max_depth=5,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_scaled, y)
    
    # Save models
    joblib.dump(model, os.path.join(model_dir, "disposal_model.joblib"))
    joblib.dump(scaler, os.path.join(model_dir, "scaler.joblib"))
    
    print(f"✓ Created and saved models in {model_dir}/")
    print(f"  - Model score: {model.score(X_scaled, y):.3f}")

if __name__ == "__main__":
    create_models()