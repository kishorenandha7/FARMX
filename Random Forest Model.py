import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.multioutput import MultiOutputClassifier
import joblib

class FertilizerCompanionPredictor:
    def __init__(self):
        self.fertilizer_encoder = LabelEncoder()
        self.companion_encoder = LabelEncoder()
        self.input_encoder = None
        self.model = None
        
    def preprocess_data(self, df, train=True):
        """Process string data into suitable format for ML models"""
        # Make a copy to avoid modifying the original data
        data = df.copy()
        
        # Define feature and target columns
        feature_cols = ['weather', 'soil_type', 'crop_type']
        
        # For training, transform target variables
        if train:
            # Encode target variables (fertilizer and companion crop)
            data['fertilizer'] = self.fertilizer_encoder.fit_transform(data['fertilizer'])
            data['companion_crop'] = self.companion_encoder.fit_transform(data['companion_crop'])
            
            # Prepare target variables
            y = data[['fertilizer', 'companion_crop']].values
            
        # Create column transformer for one-hot encoding categorical features
        if train:
            self.input_encoder = ColumnTransformer(
                transformers=[
                    ('cat', OneHotEncoder(handle_unknown='ignore'), feature_cols)
                ],
                remainder='drop'
            )
            X = self.input_encoder.fit_transform(data)
        else:
            X = self.input_encoder.transform(data)
            y = None  # No targets for prediction mode
            
        return X, y
    
    def train(self, training_data):
        """Train the model using the provided data"""
        # Preprocess the data
        X, y = self.preprocess_data(training_data, train=True)
        
        # Split into training and validation sets
        X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Define the model - Random Forest for multi-output classification
        base_clf = RandomForestClassifier(random_state=42)
        self.model = MultiOutputClassifier(base_clf)
        
        # Define parameter grid for hyperparameter tuning
        param_grid = {
            'estimator__n_estimators': [50, 100, 200],
            'estimator__max_depth': [None, 10, 20],
            'estimator__min_samples_split': [2, 5]
        }
        
        # Grid search for hyperparameter tuning
        grid_search = GridSearchCV(
            self.model, 
            param_grid,
            cv=3,
            scoring='accuracy',
            verbose=1,
            n_jobs=-1
        )
        
        # Train the model
        grid_search.fit(X_train, y_train)
        self.model = grid_search.best_estimator_
        
        # Evaluate on validation set
        y_pred = self.model.predict(X_val)
        '''
        # Calculate accuracy for each target
        fertilizer_accuracy = accuracy_score(y_val[:, 0], y_pred[:, 0])
        companion_accuracy = accuracy_score(y_val[:, 1], y_pred[:, 1])
        
        print(f"Best parameters: {grid_search.best_params_}")
        print(f"Fertilizer prediction accuracy: {fertilizer_accuracy:.4f}")
        print(f"Companion crop prediction accuracy: {companion_accuracy:.4f}")
        
        # Detailed report
        print("\nClassification Report for Fertilizer:")
        print(classification_report(y_val[:, 0], y_pred[:, 0]))
        print("\nClassification Report for Companion Crop:")
        print(classification_report(y_val[:, 1], y_pred[:, 1]))
        
        return {
            'fertilizer_accuracy': fertilizer_accuracy,
            'companion_accuracy': companion_accuracy,
            'overall_accuracy': (fertilizer_accuracy + companion_accuracy) / 2
        }'''
    
    def predict(self, input_data):
        """Make predictions for new data and return in string format"""
        # Preprocess the input data
        X, _ = self.preprocess_data(input_data, train=False)
        
        # Make predictions
        predictions = self.model.predict(X)
        
        # Convert numeric predictions back to string labels
        fertilizer_predictions = self.fertilizer_encoder.inverse_transform(predictions[:, 0])
        companion_predictions = self.companion_encoder.inverse_transform(predictions[:, 1])
        
        # Create results dataframe
        results = pd.DataFrame({
            'fertilizer': fertilizer_predictions,
            'companion_crop': companion_predictions
        })
        
        return results
    
    def save_model(self, filepath='fertilizer_companion_model.pkl'):
        """Save the trained model and encoders to a file"""
        model_data = {
            'model': self.model,
            'input_encoder': self.input_encoder,
            'fertilizer_encoder': self.fertilizer_encoder,
            'companion_encoder': self.companion_encoder
        }
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
        
    def load_model(self, filepath='fertilizer_companion_model.pkl'):
        """Load a trained model from a file"""
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.input_encoder = model_data['input_encoder']
        self.fertilizer_encoder = model_data['fertilizer_encoder']
        self.companion_encoder = model_data['companion_encoder']
        print(f"Model loaded from {filepath}")


# Example usage
if __name__ == "__main__":
    # Sample dataset for demonstration (In a real scenario, you'd load your actual data)
    data = pd.read_csv("agricultural_parameters_tamilnadu.csv")
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Initialize and train the model
    predictor = FertilizerCompanionPredictor()
    metrics = predictor.train(df)
    #print(f"Training metrics: {metrics}")
    
    # Save the model
    predictor.save_model()
    
    # Example: Make predictions for new data
    new_data = pd.DataFrame({
        'weather': ['haze'],
        'soil_type': ['dry'],
        'crop_type': ['Millet']
    })
    
    predictions = predictor.predict(new_data)
    print("\nPredictions:")
    print(predictions)
    
    # Example of loading saved model and making predictions
    new_predictor = FertilizerCompanionPredictor()
    new_predictor.load_model()
    
    predictions2 = new_predictor.predict(new_data)
    print("\nPredictions using loaded model:")
    print(predictions2)