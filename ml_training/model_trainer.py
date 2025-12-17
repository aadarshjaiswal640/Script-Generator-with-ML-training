import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import json
import os
from datetime import datetime

class MovieRatingPredictor:
    def __init__(self):
        self.models = {}
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.training_history = {
            'epochs': [],
            'train_loss': [],
            'val_loss': [],
            'train_r2': [],
            'val_r2': []
        }
        
    def load_and_preprocess_data(self, filepath='data/datasets/movies_dataset.csv'):
        df = pd.read_csv(filepath)
        
        df = df.dropna()
        
        categorical_columns = ['genre', 'secondary_genre', 'director', 
                               'production_company', 'rating_category']
        
        for col in categorical_columns:
            if col in df.columns:
                le = LabelEncoder()
                df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
        
        self.feature_columns = [
            'genre_encoded', 'secondary_genre_encoded', 'year', 'runtime',
            'budget', 'director_encoded', 'production_company_encoded',
            'rating_category_encoded', 'votes', 'popularity_score'
        ]
        
        self.feature_columns = [col for col in self.feature_columns if col in df.columns]
        
        X = df[self.feature_columns]
        y = df['rating']
        
        return X, y, df
    
    def train_models(self, X, y):
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        
        model_configs = {
            'Linear Regression': LinearRegression(),
            'Random Forest': RandomForestRegressor(
                n_estimators=100, max_depth=15, random_state=42, n_jobs=-1
            ),
            'Gradient Boosting': GradientBoostingRegressor(
                n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42
            )
        }
        
        results = {}
        
        for name, model in model_configs.items():
            print(f"Training {name}...")
            
            if name == 'Linear Regression':
                model.fit(X_train_scaled, y_train)
                train_pred = model.predict(X_train_scaled)
                val_pred = model.predict(X_val_scaled)
            else:
                model.fit(X_train, y_train)
                train_pred = model.predict(X_train)
                val_pred = model.predict(X_val)
            
            train_mse = mean_squared_error(y_train, train_pred)
            val_mse = mean_squared_error(y_val, val_pred)
            train_r2 = r2_score(y_train, train_pred)
            val_r2 = r2_score(y_val, val_pred)
            train_mae = mean_absolute_error(y_train, train_pred)
            val_mae = mean_absolute_error(y_val, val_pred)
            
            self.models[name] = model
            
            results[name] = {
                'train_mse': float(train_mse),
                'val_mse': float(val_mse),
                'train_r2': float(train_r2),
                'val_r2': float(val_r2),
                'train_mae': float(train_mae),
                'val_mae': float(val_mae),
                'train_rmse': float(np.sqrt(train_mse)),
                'val_rmse': float(np.sqrt(val_mse))
            }
            
            self.training_history['epochs'].append(name)
            self.training_history['train_loss'].append(float(train_mse))
            self.training_history['val_loss'].append(float(val_mse))
            self.training_history['train_r2'].append(float(train_r2))
            self.training_history['val_r2'].append(float(val_r2))
        
        return results, X_train, X_val, y_train, y_val
    
    def get_feature_importance(self):
        if 'Random Forest' in self.models:
            model = self.models['Random Forest']
            importance = model.feature_importances_
            
            feature_importance = []
            for i, col in enumerate(self.feature_columns):
                feature_importance.append({
                    'feature': col.replace('_encoded', ''),
                    'importance': float(importance[i])
                })
            
            feature_importance.sort(key=lambda x: x['importance'], reverse=True)
            return feature_importance
        return []
    
    def save_results(self, results, stats):
        results_dir = 'data/ml_results'
        os.makedirs(results_dir, exist_ok=True)
        
        output = {
            'timestamp': datetime.now().isoformat(),
            'model_results': results,
            'dataset_stats': stats,
            'feature_importance': self.get_feature_importance(),
            'training_history': self.training_history
        }
        
        with open(f'{results_dir}/training_results.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        return output

def train_ml_models():
    predictor = MovieRatingPredictor()
    
    print("Loading and preprocessing data...")
    X, y, df = predictor.load_and_preprocess_data()
    
    dataset_stats = {
        'total_movies': len(df),
        'avg_rating': float(df['rating'].mean()),
        'genre_distribution': df['genre'].value_counts().to_dict(),
        'year_range': {
            'min': int(df['year'].min()),
            'max': int(df['year'].max())
        },
        'rating_distribution': {
            'mean': float(df['rating'].mean()),
            'std': float(df['rating'].std()),
            'min': float(df['rating'].min()),
            'max': float(df['rating'].max())
        },
        'budget_stats': {
            'mean': float(df['budget'].mean()),
            'median': float(df['budget'].median())
        },
        'revenue_stats': {
            'mean': float(df['revenue'].mean()),
            'median': float(df['revenue'].median())
        }
    }
    
    print("Training models...")
    results, X_train, X_val, y_train, y_val = predictor.train_models(X, y)
    
    print("\nModel Results:")
    for model_name, metrics in results.items():
        print(f"\n{model_name}:")
        print(f"  Validation R²: {metrics['val_r2']:.4f}")
        print(f"  Validation RMSE: {metrics['val_rmse']:.4f}")
        print(f"  Validation MAE: {metrics['val_mae']:.4f}")
    
    output = predictor.save_results(results, dataset_stats)
    print("\nResults saved successfully!")
    
    return output

if __name__ == '__main__':
    train_ml_models()
