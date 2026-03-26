import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from loguru import logger

class FactorModelDecomposition:
    """
    Implements a simplified Barra-style 3-factor model:
    1. Market (NIFTY 50 Return)
    2. Sector (e.g., Bank Nifty, IT index proxy)
    3. Momentum (12m-1m proxy)
    
    The goal is to extract the idiosyncratic 'alpha' return (the residual).
    """
    def __init__(self):
        self.market_col = 'nifty_return'
        self.sector_col = 'sector_return'
        self.mom_col = 'momentum_factor_return'

    def decompose_returns(self, df: pd.DataFrame, target_return_col: str = 'log_return') -> pd.DataFrame:
        """
        Runs a rolling or cross-sectional regression of stock returns against the 3 factors.
        df must contain the factor returns for the timestamp.
        Returns df with 'idiosyncratic_return' calculated.
        """
        required_cols = [target_return_col, self.market_col, self.sector_col, self.mom_col]
        
        # Check if we have the columns
        if not all(col in df.columns for col in required_cols):
            logger.warning(f"Missing factor columns for decomposition. Needed: {required_cols}")
            # If missing, we assume base return is alpha for now
            df['idiosyncratic_return'] = df.get(target_return_col, 0.0)
            return df
            
        df['idiosyncratic_return'] = np.nan
        
        # Group by time to run cross-sectional regressions
        for time_idx, group in df.groupby('bar_time'):
            if len(group) < 10: # Need enough stocks for meaningful cross-sectional regression
                df.loc[group.index, 'idiosyncratic_return'] = group[target_return_col]
                continue
                
            X = group[[self.market_col, self.sector_col, self.mom_col]].values
            y = group[target_return_col].values
            
            # Drop NaNs
            mask = ~np.isnan(X).any(axis=1) & ~np.isnan(y)
            if mask.sum() < 10:
                df.loc[group.index, 'idiosyncratic_return'] = group[target_return_col]
                continue
                
            model = LinearRegression(fit_intercept=True)
            model.fit(X[mask], y[mask])
            
            # The residual is the strictly idiosyncratic return (the alpha we want to predict)
            residuals = y - model.predict(X)
            df.loc[group.index[mask], 'idiosyncratic_return'] = residuals
            
        logger.info("3-Factor Barra-style decomposition completed. 'idiosyncratic_return' added.")
        return df

factor_model = FactorModelDecomposition()
