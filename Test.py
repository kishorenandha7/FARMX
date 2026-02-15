# main.py
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog
from kivymd.uix.spinner import MDSpinner
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.toolbar import MDTopAppBar
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.properties import ObjectProperty
import sqlite3
import threading
import time
import os
import requests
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

# Set your Weatherstack API key
API_KEY = "8002d2e83779e2427a97cd8eafccef3c"

# Define the base URL for the Weatherstack API
BASE_URL = "http://api.weatherstack.com/current"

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
        
    '''def load_model(self, filepath='fertilizer_companion_model.pkl'):
        """Load a trained model from a file"""
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.input_encoder = model_data['input_encoder']
        self.fertilizer_encoder = model_data['fertilizer_encoder']
        self.companion_encoder = model_data['companion_encoder']
        print(f"Model loaded from {filepath}")'''

# Mock ML module (to be replaced with actual ML module)
class MLModule:
    def predict_fertilizer(self, crop_type, location, soil_type):
        # Simulate processing time
        # Parameters for the API request
        def get_weather(location):
            params = {
                'access_key': API_KEY,
                'query': location
            }
            
            # Make a GET request to the Weatherstack API
            response = requests.get(BASE_URL, params=params)
            
            # Parse the JSON response
            data = response.json()
            
            # Check for errors in the response
            if response.status_code == 200 and 'error' not in data:
                # Extract relevant weather details
                location_name = f"{data['location']['name']}, {data['location']['country']}"
                temperature = data['current']['temperature']
                weather_description = ', '.join(data['current']['weather_descriptions'])
                
                print(f"Location: {location_name}")
                print(f"Temperature: {temperature}°C")
                print(f"Weather Description: {weather_description}")
                return weather_description
            else:
                # Handle errors (e.g., invalid location or API key issues)
                print(f"Error: {data.get('error', {}).get('info', 'Unknown error')}")
        time.sleep(2)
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
            'weather': [get_weather(location)],
            'soil_type': [soil_type],
            'crop_type': [crop_type]
        })
        
        predictions = predictor.predict(new_data)
        #print("\nPredictions:")
        #print(predictions)
        
        # Example of loading saved model and making predictions
        '''new_predictor = FertilizerCompanionPredictor()
        new_predictor.load_model()
        
        predictions2 = new_predictor.predict(new_data)
        #print("\nPredictions using loaded model:")
        print(predictions2)'''
        
        return {"fertilizer": (predictions.iloc[0]["fertilizer"]).upper(), "companion_crop": (predictions.iloc[0]["companion_crop"]).upper()}

# Initialize Database
def init_database():
    # Check if database file exists - if it does, we'll need to either drop tables or alter them
    db_exists = os.path.exists('farmx.db')
    
    conn = sqlite3.connect('farmx.db')
    cursor = conn.cursor()
    
    # If database already exists, drop the users table to create it with the correct schema
    if db_exists:
        cursor.execute("DROP TABLE IF EXISTS users")
    
    # Create the users table with the correct column name (name instead of full_name)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT,
        location TEXT
    )
    ''')
    
    conn.commit()
    conn.close()

# Login Screen
class LoginScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.spacing = dp(20)
        self.padding = dp(20)
        
        # Layout for the screen
        layout = MDBoxLayout(orientation="vertical", spacing=dp(20), padding=dp(30))
        
        # Logo and App name
        logo_layout = MDBoxLayout(orientation="vertical", 
                                 size_hint_y=None, 
                                 height=dp(200),
                                 pos_hint={"center_x": 0.5})
        
        logo = Image(source="C:\\Users\\Nandhakishore\\Desktop\\Python\\FarmX\\OIP.jpeg", 
                    size_hint=(None, None), 
                    size=(dp(150), dp(150)),
                    pos_hint={"center_x": 0.5})
        
        app_name = MDLabel(text="FARMX", 
                          halign="center",
                          font_style="H4",
                          theme_text_color="Primary")
        
        logo_layout.add_widget(logo)
        logo_layout.add_widget(app_name)
        
        # Username field
        self.username = MDTextField(
            hint_text="Username",
            icon_right="account",
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        # Password field
        self.password = MDTextField(
            hint_text="Password",
            icon_right="lock",
            password=True,
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        # Login button
        login_button = MDRaisedButton(
            text="LOGIN",
            pos_hint={"center_x": 0.5},
            size_hint_x=None,
            width=dp(200),
            md_bg_color=(0.2, 0.7, 0.3, 1),
            on_release=self.login
        )
        
        # Register link
        register_button = MDFlatButton(
            text="New User? Register Here",
            pos_hint={"center_x": 0.5},
            theme_text_color="Custom",
            text_color=(0.2, 0.7, 0.3, 1),
            on_release=self.go_to_register
        )
        
        # Add widgets to layout
        layout.add_widget(logo_layout)
        layout.add_widget(self.username)
        layout.add_widget(self.password)
        layout.add_widget(login_button)
        layout.add_widget(register_button)
        
        self.add_widget(layout)
    
    def login(self, instance):
        username = self.username.text
        password = self.password.text
        
        if not username or not password:
            self.show_dialog("Please enter both username and password.")
            return
        
        conn = sqlite3.connect('farmx.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            self.manager.current = "home"
            self.manager.get_screen("home").user_id = user[0]
            self.manager.get_screen("home").user_location = user[4]
        else:
            self.show_dialog("Invalid username or password.")
    
    def go_to_register(self, instance):
        self.manager.current = "register"
    
    def show_dialog(self, text):
        dialog = MDDialog(
            title="Alert",
            text=text,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=lambda x: dialog.dismiss()
                ),
            ],
        )
        dialog.open()

# Register Screen
class RegisterScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.spacing = dp(20)
        self.padding = dp(20)
        
        # Layout for the screen
        layout = MDBoxLayout(orientation="vertical", spacing=dp(20), padding=dp(30))
        
        # Top app bar with back button
        toolbar = MDTopAppBar(
            title="Registration",
            pos_hint={"top": 1},
            elevation=0,
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            md_bg_color=(0.2, 0.7, 0.3, 1)
        )
        
        # Input fields - using full_name as variable but keeping "name" in the database
        self.full_name = MDTextField(
            hint_text="Full Name",
            icon_right="account",
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        self.username = MDTextField(
            hint_text="Username",
            icon_right="account",
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        self.password = MDTextField(
            hint_text="Password",
            icon_right="lock",
            password=True,
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        self.location = MDTextField(
            hint_text="Location",
            icon_right="map-marker",
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        # Register button
        register_button = MDRaisedButton(
            text="REGISTER",
            pos_hint={"center_x": 0.5},
            size_hint_x=None,
            width=dp(200),
            md_bg_color=(0.2, 0.7, 0.3, 1),
            on_release=self.register
        )
        
        # Add widgets to layout
        layout.add_widget(toolbar)
        # Add some space after toolbar
        layout.add_widget(MDBoxLayout(size_hint_y=None, height=dp(20)))
        layout.add_widget(self.full_name)
        layout.add_widget(self.username)
        layout.add_widget(self.password)
        layout.add_widget(self.location)
        layout.add_widget(register_button)
        
        self.add_widget(layout)
    
    def register(self, instance):
        full_name = self.full_name.text
        username = self.username.text
        password = self.password.text
        location = self.location.text
        
        if not username or not password:
            self.show_dialog("Username and password are required.")
            return
        
        try:
            conn = sqlite3.connect('farmx.db')
            cursor = conn.cursor()
            # Using "name" column instead of "full_name"
            cursor.execute("INSERT INTO users (username, password, name, location) VALUES (?, ?, ?, ?)", 
                         (username, password, full_name, location))
            conn.commit()
            conn.close()
            self.show_dialog("Registration successful!", go_to_login=True)
        except sqlite3.IntegrityError:
            self.show_dialog("Username already exists. Please choose another.")
    
    def go_back(self):
        self.manager.current = "login"
    
    def show_dialog(self, text, go_to_login=False):
        def dismiss_callback(instance):
            dialog.dismiss()
            if go_to_login:
                self.manager.current = "login"
        
        dialog = MDDialog(
            title="Alert",
            text=text,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=dismiss_callback
                ),
            ],
        )
        dialog.open()

# Home Screen
class HomeScreen(MDScreen):
    user_id = None
    user_location = ""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        
        # Layout for the screen
        self.layout = MDBoxLayout(orientation="vertical")
        
        # Toolbar
        self.toolbar = MDTopAppBar(
            title="FARMX",
            right_action_items=[["logout", lambda x: self.logout()]],
            md_bg_color=(0.2, 0.7, 0.3, 1)
        )
        
        # Content layout
        content_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(20),
            padding=dp(20)
        )
        
        # Welcome message
        self.welcome_label = MDLabel(
            text="Welcome to FarmX!",
            halign="center",
            font_style="H5",
            theme_text_color="Primary"
        )
        
        # Form layout
        form_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(20),
            size_hint_y=None,
            height=dp(300),
            pos_hint={"center_x": 0.5, "center_y": 0.6}
        )
        
        # Input fields
        self.crop_type = MDTextField(
            hint_text="Crop Type (e.g., Rice, Wheat, Cotton)",
            helper_text="Enter the type of crop you want to grow",
            helper_text_mode="on_focus",
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        self.soil_type = MDTextField(
            hint_text="Soil Type (e.g., Sandy, Clay, Loamy)",
            helper_text="Enter your soil type",
            helper_text_mode="on_focus",
            size_hint_x=None,
            width=dp(300),
            pos_hint={"center_x": 0.5}
        )
        
        # Submit button
        submit_button = MDRaisedButton(
            text="GET RECOMMENDATIONS",
            pos_hint={"center_x": 0.5},
            size_hint_x=None,
            width=dp(250),
            md_bg_color=(0.2, 0.7, 0.3, 1),
            on_release=self.get_recommendations
        )
        
        # Add input fields to form layout
        form_layout.add_widget(self.crop_type)
        form_layout.add_widget(self.soil_type)
        form_layout.add_widget(submit_button)
        
        # Result card (initially hidden)
        self.result_card = MDCard(
            orientation="vertical",
            size_hint=(None, None),
            size=(dp(320), dp(200)),
            pos_hint={"center_x": 0.5},
            elevation=1,
            padding=dp(20),
            spacing=dp(10),
            opacity=0  # Initially invisible
        )
        
        self.fertilizer_label = MDLabel(
            text="Recommended Fertilizer: ",
            theme_text_color="Primary"
        )
        
        self.companion_crop_label = MDLabel(
            text="Companion Crop: ",
            theme_text_color="Primary"
        )
        
        self.result_card.add_widget(MDLabel(
            text="Recommendations",
            font_style="H6",
            halign="center",
            size_hint_y=None,
            height=dp(30)
        ))
        self.result_card.add_widget(self.fertilizer_label)
        self.result_card.add_widget(self.companion_crop_label)
        
        # Loading spinner (initially hidden)
        self.spinner = MDSpinner(
            size_hint=(None, None),
            size=(dp(46), dp(46)),
            pos_hint={'center_x': .5, 'center_y': .5},
            active=False
        )
        
        # Add widgets to content layout
        content_layout.add_widget(self.welcome_label)
        content_layout.add_widget(form_layout)
        content_layout.add_widget(self.result_card)
        content_layout.add_widget(self.spinner)
        
        # Add toolbar and content to main layout
        self.layout.add_widget(self.toolbar)
        self.layout.add_widget(content_layout)
        
        self.add_widget(self.layout)
        
        # Initialize ML module
        self.ml_module = MLModule()
    
    def on_enter(self):
        # Called when screen is entered
        if self.user_location:
            self.welcome_label.text = f"Welcome to FarmX! Your location: {self.user_location}"
    
    def get_recommendations(self, instance):
        crop_type = self.crop_type.text
        soil_type = self.soil_type.text
        location = self.user_location
        
        if not crop_type or not soil_type:
            self.show_dialog("Please enter both crop type and soil type.")
            return
        
        # Show spinner during processing
        self.spinner.active = True
        self.result_card.opacity = 0
        
        # Run ML prediction in a separate thread
        threading.Thread(target=self._process_recommendation, 
                        args=(crop_type, location, soil_type)).start()
    
    def _process_recommendation(self, crop_type, location, soil_type):
        # Get prediction from ML module
        result = self.ml_module.predict_fertilizer(crop_type, location, soil_type)
        
        # Update UI in the main thread
        def update_ui(dt):
            self.fertilizer_label.text = f"Recommended Fertilizer: {result['fertilizer']}"
            self.companion_crop_label.text = f"Companion Crop: {result['companion_crop']}"
            self.spinner.active = False
            self.result_card.opacity = 1
        
        from kivy.clock import Clock
        Clock.schedule_once(update_ui, 0)
    
    def logout(self):
        self.manager.current = "login"
        # Reset fields
        self.crop_type.text = ""
        self.soil_type.text = ""
        self.result_card.opacity = 0
    
    def show_dialog(self, text):
        dialog = MDDialog(
            title="Alert",
            text=text,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=lambda x: dialog.dismiss()
                ),
            ],
        )
        dialog.open()

# Main App
class FarmXApp(MDApp):

    def build(self):
        # Initialize the database
        init_database()
        
        # Set theme
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.primary_hue = "700"
        self.theme_cls.accent_palette = "Brown"
        
        # Create screen manager
        sm = MDScreenManager()
        
        # Add screens
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(RegisterScreen(name="register"))
        sm.add_widget(HomeScreen(name="home"))
        
        return sm

if __name__ == "__main__":
    # Create an assets folder for the logo
    import os
    if not os.path.exists("assets"):
        os.makedirs("assets")
    
    FarmXApp().run()