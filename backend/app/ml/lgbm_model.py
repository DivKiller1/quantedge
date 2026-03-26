import lightgbm as lgb
import pandas as pd
import numpy as np
import os
import gc
from loguru import logger
from app.config import settings

class LightGBMModel:
    """
    Memory-safe implementation for 10D and 1M horizon models.
    Tuned specifically for 8GB overall system limit (~400MB model size).
    """
    def __init__(self, horizon: str = '10d'):
        self.horizon = horizon
        self.model_path = os.path.join(settings.model_path, f"lgbm_{horizon}.txt")
        self.model = None
        
        # Hyperparameters chosen to strictly bound RAM usage while maintaining performance
        self.params = {
            'objective': 'regression',
            'metric': 'rmse',
            'num_leaves': 31, # Bound complexity
            'max_depth': 6, # Typical sweet spot for tabular finance
            'learning_rate': 0.05,
            'feature_fraction': 0.7, # Subsample features for variance reduction
            'bagging_fraction': 0.7,
            'bagging_freq': 5,
            'verbose': -1,
            'num_threads': 4 # Limit CPU threads so GUI doesn't freeze
        }
        
        if horizon == '1m':
            self.params['learning_rate'] = 0.02
            self.params['num_leaves'] = 45 # Slightly deeper for structural 1M trends
            
    def train_safe(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series):
        """
        Trains the model and explicitly garbage collects intermediate datasets.
        """
        logger.info(f"Training LightGBM {self.horizon} model...")
        
        train_data = lgb.Dataset(X_train, label=y_train)
        val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)
        
        # Force garbage collection of pandas DFs if not used externally
        # to ensure peak RAM stays reasonable
        
        self.model = lgb.train(
            self.params,
            train_data,
            num_boost_round=1000,
            valid_sets=[train_data, val_data],
            callbacks=[lgb.early_stopping(stopping_rounds=50)]
        )
        
        # Save explicitly
        os.makedirs(settings.model_path, exist_ok=True)
        self.model.save_model(self.model_path)
        logger.info(f"Saved {self.horizon} model to {self.model_path}")
        
        # Aggressive memory cleanup
        del train_data
        del val_data
        gc.collect()
        
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if self.model is None:
            if os.path.exists(self.model_path):
                self.model = lgb.Booster(model_file=self.model_path)
            else:
                logger.error(f"Model {self.horizon} not found. Cannot predict.")
                return np.zeros(len(X))
                
        return self.model.predict(X, num_iteration=self.model.best_iteration)

lgbm_10d = LightGBMModel(horizon='10d')
lgbm_1m = LightGBMModel(horizon='1m')
