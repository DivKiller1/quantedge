from sklearn.linear_model import ElasticNetCV
import pandas as pd
import numpy as np
import joblib
import os
import gc
from loguru import logger
from app.config import settings

class ElasticNetModel:
    """
    Parsimonious structural anchors for 3M and 1Y horizons.
    Helps prevent overfitting on long-horizon, overlapping returns.
    """
    def __init__(self, horizon: str = '3m'):
        self.horizon = horizon
        self.model_path = os.path.join(settings.model_path, f"elasticnet_{horizon}.pkl")
        
        # Cross-validated ElasticNet. l1_ratio 0.5 balances Lasso (selection) and Ridge (shrinkage)
        self.model = ElasticNetCV(
            l1_ratio=[0.1, 0.5, 0.7, 0.9, 0.95, 0.99, 1.0],
            eps=1e-3, n_alphas=100, alphas=None, 
            fit_intercept=True, cv=5, n_jobs=4,
            max_iter=5000, tol=1e-4, random_state=42
        )
        self.is_trained = False
        
    def train_safe(self, X_train: pd.DataFrame, y_train: pd.Series):
        logger.info(f"Training ElasticNet {self.horizon} model...")
        
        # Standardize features (Required for ElasticNet)
        from sklearn.preprocessing import StandardScaler
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X_train)
        
        self.model.fit(X_scaled, y_train)
        self.is_trained = True
        
        logger.info(f"Optimal alpha: {self.model.alpha_:.4f}, l1_ratio: {self.model.l1_ratio_:.2f}")
        
        # Save explicitly
        os.makedirs(settings.model_path, exist_ok=True)
        joblib.dump({'model': self.model, 'scaler': self.scaler}, self.model_path)
        logger.info(f"Saved ElasticNet {self.horizon} to {self.model_path}")
        
        # Cleanup
        del X_scaled
        gc.collect()

    def load(self):
        if os.path.exists(self.model_path):
            data = joblib.load(self.model_path)
            self.model = data['model']
            self.scaler = data['scaler']
            self.is_trained = True
        else:
            logger.error(f"ElasticNet {self.horizon} not found.")

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_trained:
            self.load()
        if not self.is_trained: return np.zeros(len(X))
        
        X_scaled = self.scaler.transform(X)
        preds = self.model.predict(X_scaled)
        del X_scaled
        return preds

elasticnet_3m = ElasticNetModel('3m')
elasticnet_1y = ElasticNetModel('1m') # Using 1m for 1y anchor example
