from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.button import MDFillRoundFlatButton, MDFlatButton, MDRaisedButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.card import MDCard
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.dialog import MDDialog
from kivymd.uix.spinner import MDSpinner
from kivymd.uix.list import TwoLineAvatarListItem, ImageLeftWidget
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.properties import StringProperty, ObjectProperty
from kivy.metrics import dp
import sqlite3
import os
import hashlib
import json
from datetime import datetime

# Set window size
Window.size = (360, 640)

# KV language string
KV = '''
#:import get_color_from_hex kivy.utils.get_color_from_hex

<SplashScreen>:
    name: "splash"
    canvas.before:
        Color:
            rgba: get_color_from_hex("#F1F8E9")
        Rectangle:
            pos: self.pos
            size: self.size
    
    FloatLayout:
        Image:
            id: logo
            source: "assets/farm_logo.png"
            size_hint: None, None
            size: dp(150), dp(150)
            pos_hint: {"center_x": 0.5, "center_y": 0.6}
            opacity: 0
        
        MDLabel:
            id: title
            text: "FARMX"
            font_style: "H4"
            halign: "center"
            theme_text_color: "Custom"
            text_color: get_color_from_hex("#33691E") 
            pos_hint: {"center_x": 0.5, "center_y": 0.4}
            opacity: 0
        
        MDLabel:
            id: subtitle
            text: "Smart farming solutions"
            font_style: "Subtitle1"
            halign: "center"
            theme_text_color: "Custom"
            text_color: get_color_from_hex("#558B2F")
            pos_hint: {"center_x": 0.5, "center_y": 0.35}
            opacity: 0
        
        MDSpinner:
            id: spinner
            size_hint: None, None
            size: dp(46), dp(46)
            pos_hint: {"center_x": 0.5, "center_y": 0.2}
            active: True
            color: get_color_from_hex("#558B2F")
            opacity: 0

<LoginScreen>:
    name: "login"
    canvas.before:
        Color:
            rgba: get_color_from_hex("#F1F8E9")
        Rectangle:
            pos: self.pos
            size: self.size
    
    MDBoxLayout:
        orientation: "vertical"
        padding: dp(20)
        spacing: dp(10)
        
        MDBoxLayout:
            adaptive_height: True
            padding: [0, dp(20), 0, dp(20)]
            
            Image:
                source: "assets/farm_logo.png"
                size_hint: None, None
                size: dp(80), dp(80)
                pos_hint: {"center_y": 0.5}
            
            MDLabel:
                text: "FarmX"
                font_style: "H5"
                theme_text_color: "Custom"
                text_color: get_color_from_hex("#33691E")
                pos_hint: {"center_y": 0.5}
        
        MDLabel:
            text: "Welcome Back"
            font_style: "H6"
            halign: "center"
            adaptive_height: True
        
        MDLabel:
            text: "Login to access your farming assistant"
            theme_text_color: "Secondary"
            halign: "center"
            adaptive_height: True
        
        Widget:
            size_hint_y: 0.1
        
        MDTextField:
            id: username_field
            hint_text: "Username"
            icon_right: "account"
            helper_text: "Enter your username"
            helper_text_mode: "on_focus"
            size_hint_x: 0.85
            pos_hint: {"center_x": 0.5}
            
        MDTextField:
            id: password_field
            hint_text: "Password"
            icon_right: "eye-off"
            helper_text: "Enter your password"
            helper_text_mode: "on_focus"
            password: True
            size_hint_x: 0.85
            pos_hint: {"center_x": 0.5}
            
        Widget:
            size_hint_y: 0.05
            
        MDFillRoundFlatButton:
            text: "LOGIN"
            pos_hint: {"center_x": 0.5}
            size_hint_x: 0.7
            md_bg_color: get_color_from_hex("#558B2F")
            on_release: root.login()
            
        MDFlatButton:
            text: "Don't have an account? Sign Up"
            pos_hint: {"center_x": 0.5}
            theme_text_color: "Custom"
            text_color: get_color_from_hex("#558B2F")
            on_release: root.go_to_signup()
            
        Widget:
            size_hint_y: 0.1

<SignupScreen>:
    name: "signup"
    canvas.before:
        Color:
            rgba: get_color_from_hex("#F1F8E9")
        Rectangle:
            pos: self.pos
            size: self.size
    
    MDBoxLayout:
        orientation: "vertical"
        padding: dp(20)
        spacing: dp(10)
        
        MDBoxLayout:
            adaptive_height: True
            
            MDIconButton:
                icon: "arrow-left"
                pos_hint: {"center_y": 0.5}
                theme_text_color: "Custom"
                text_color: get_color_from_hex("#33691E")
                on_release: root.go_to_login()
                
            MDLabel:
                text: "Create Account"
                font_style: "H6"
                theme_text_color: "Custom"
                text_color: get_color_from_hex("#33691E")
                pos_hint: {"center_y": 0.5}
        
        Widget:
            size_hint_y: 0.02
            
        MDTextField:
            id: full_name_field
            hint_text: "Full Name"
            icon_right: "account"
            helper_text: "Enter your full name"
            helper_text_mode: "on_focus"
            size_hint_x: 0.9
            pos_hint: {"center_x": 0.5}
            
        MDTextField:
            id: email_field
            hint_text: "Email"
            icon_right: "email"
            helper_text: "Enter your email address"
            helper_text_mode: "on_focus"
            size_hint_x: 0.9
            pos_hint: {"center_x": 0.5}
            
        MDTextField:
            id: new_username_field
            hint_text: "Username"
            icon_right: "account-circle"
            helper_text: "Choose a unique username"
            helper_text_mode: "on_focus"
            size_hint_x: 0.9
            pos_hint: {"center_x": 0.5}
            
        MDTextField:
            id: new_password_field
            hint_text: "Password"
            icon_right: "key-variant"
            helper_text: "At least 6 characters"
            helper_text_mode: "on_focus"
            password: True
            size_hint_x: 0.9
            pos_hint: {"center_x": 0.5}
            
        MDTextField:
            id: confirm_password_field
            hint_text: "Confirm Password"
            icon_right: "key-variant"
            helper_text: "Re-enter your password"
            helper_text_mode: "on_focus"
            password: True
            size_hint_x: 0.9
            pos_hint: {"center_x": 0.5}
            
        Widget:
            size_hint_y: 0.05
            
        MDFillRoundFlatButton:
            text: "SIGN UP"
            pos_hint: {"center_x": 0.5}
            size_hint_x: 0.7
            md_bg_color: get_color_from_hex("#558B2F")
            on_release: root.signup()
            
        Widget:
            size_hint_y: 0.05

<HomeScreen>:
    name: "home"
    canvas.before:
        Color:
            rgba: get_color_from_hex("#F1F8E9")
        Rectangle:
            pos: self.pos
            size: self.size
    
    MDBoxLayout:
        orientation: "vertical"
        
        MDTopAppBar:
            title: "FarmPredict"
            left_action_items: [["menu", lambda x: app.open_menu()]]
            right_action_items: [["logout", lambda x: root.logout()]]
            md_bg_color: get_color_from_hex("#558B2F")
            specific_text_color: get_color_from_hex("#FFFFFF")
            elevation: 2
            
        MDBoxLayout:
            orientation: "vertical"
            padding: dp(16)
            spacing: dp(16)
            
            MDLabel:
                id: welcome_label
                text: f"Welcome, {root.username}!"
                font_style: "H5"
                theme_text_color: "Custom"
                text_color: get_color_from_hex("#33691E")
                
            MDCard:
                orientation: "vertical"
                padding: dp(16)
                size_hint: 1, None
                height: "160dp"
                elevation: 1
                md_bg_color: get_color_from_hex("#DCEDC8")
                radius: [dp(8)]
                
                MDLabel:
                    text: "Prediction Service"
                    font_style: "H6"
                    theme_text_color: "Custom"
                    text_color: get_color_from_hex("#33691E")
                    size_hint_y: None
                    height: self.texture_size[1]
                    
                MDLabel:
                    text: "Get fertilizer and companion crop recommendations"
                    theme_text_color: "Secondary"
                    size_hint_y: None
                    height: self.texture_size[1]
                    
                MDFillRoundFlatButton:
                    text: "START PREDICTION"
                    pos_hint: {"center_x": 0.5}
                    md_bg_color: get_color_from_hex("#558B2F")
                    on_release: app.launch_prediction()
            
            MDLabel:
                text: "Recent Predictions"
                font_style: "H6"
                theme_text_color: "Custom"
                text_color: get_color_from_hex("#33691E")
                size_hint_y: None
                height: self.texture_size[1]
                
            ScrollView:
                id: prediction_scroll
                size_hint: 1, 1
                do_scroll_x: False
                
                MDList:
                    id: prediction_list
                    padding: 0
'''

class SplashScreen(MDScreen):
    def on_enter(self):
        # Create assets folder if it doesn't exist
        if not os.path.exists('assets'):
            os.makedirs('assets')
            
        # Create a placeholder logo if needed
        if not os.path.exists('assets/farm_logo.png'):
            self.create_placeholder_logo()
            
        # Start the animation sequence
        Clock.schedule_once(self.start_animations, 0.3)
    
    def create_placeholder_logo(self):
        """Creates a simple placeholder logo for the app"""
        try:
            from PIL import Image, ImageDraw
            
            # Create a green circle with plant icon
            img_size = 400
            img = Image.new('RGBA', (img_size, img_size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Draw circle background
            circle_radius = img_size // 2 - 10
            draw.ellipse((10, 10, img_size - 10, img_size - 10), 
                         fill=(85, 139, 47, 255))  # Green background
            
            # Draw a simple plant (3 leaves)
            stem_width = 20
            draw.rectangle(
                (img_size//2 - stem_width//2, img_size//2, 
                 img_size//2 + stem_width//2, img_size - 60),
                fill=(241, 248, 233, 255)  # Light green stem
            )
            
            # Draw leaves
            leaf_points = [
                # Left leaf
                [(img_size//2, img_size//2 + 20), 
                 (img_size//2 - 80, img_size//2 - 40),
                 (img_size//2, img_size//2 - 20)],
                # Right leaf
                [(img_size//2, img_size//2 + 20),
                 (img_size//2 + 80, img_size//2 - 40),
                 (img_size//2, img_size//2 - 20)],
                # Top leaf
                [(img_size//2 - 20, img_size//2),
                 (img_size//2, img_size//2 - 100),
                 (img_size//2 + 20, img_size//2)]
            ]
            
            for leaf in leaf_points:
                draw.polygon(leaf, fill=(241, 248, 233, 255))  # Light green leaves
            
            # Save the image
            img.save('assets/farm_logo.png')
            print("Created placeholder logo")
        except ImportError:
            # If PIL is not available, create a very basic image
            import numpy as np
            array = np.zeros((400, 400, 4), dtype=np.uint8)
            # Green background
            array[:, :, 1] = 139  # Green channel
            array[:, :, 3] = 255  # Alpha channel
            
            # Save as PNG
            try:
                from imageio import imwrite
                imwrite('assets/farm_logo.png', array)
                print("Created basic placeholder logo with imageio")
            except ImportError:
                print("Could not create logo: PIL or imageio required")
    
    def start_animations(self, dt):
        # Animate the logo first
        logo_anim = Animation(opacity=1, duration=1)
        logo_anim.start(self.ids.logo)
        
        # Then animate the title with a slight delay
        title_anim = Animation(opacity=0, duration=0) + Animation(opacity=1, duration=1)
        title_anim.start(self.ids.title)
        
        # Then animate the subtitle
        subtitle_anim = Animation(opacity=0, duration=0.5) + Animation(opacity=1, duration=1)
        subtitle_anim.start(self.ids.subtitle)
        
        # Finally show the spinner
        spinner_anim = Animation(opacity=0, duration=1) + Animation(opacity=1, duration=0.5)
        spinner_anim.start(self.ids.spinner)
        
        # Schedule transition to login screen
        Clock.schedule_once(self.go_to_login, 3.5)
    
    def go_to_login(self, dt):
        # Create a fade out animation for all elements
        fade_out = Animation(opacity=0, duration=0.5)
        fade_out.start(self.ids.logo)
        fade_out.start(self.ids.title)
        fade_out.start(self.ids.subtitle)
        fade_out.start(self.ids.spinner)
        
        # After fade out, switch screen
        Clock.schedule_once(lambda x: self.manager.switch_screen("login"), 0.7)

class LoginScreen(MDScreen):
    def on_enter(self):
        # Reset fields
        self.ids.username_field.text = ""
        self.ids.password_field.text = ""
    
    def login(self):
        username = self.ids.username_field.text.strip()
        password = self.ids.password_field.text.strip()
        
        if not username or not password:
            self.show_dialog("Error", "Please enter both username and password")
            return
        
        # Hash password for comparison
        hashed_pw = self.hash_password(password)
        
        # Verify credentials
        if self.verify_credentials(username, hashed_pw):
            # Set username for home screen
            home_screen = self.manager.get_screen("home")
            home_screen.username = username
            
            # Show a brief success message
            self.show_dialog("Success", "Login successful!")
            
            # Navigate to home screen after a brief delay
            Clock.schedule_once(lambda x: self.manager.switch_screen("home"), 1)
        else:
            self.show_dialog("Error", "Invalid username or password")
    
    def hash_password(self, password):
        """Simple password hashing"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_credentials(self, username, hashed_password):
        """Verify user credentials against database"""
        # Connect to database
        conn = sqlite3.connect('farm_app.db')
        cursor = conn.cursor()
        
        # Check if user exists with this password
        cursor.execute(
            "SELECT id FROM users WHERE username = ? AND password = ?", 
            (username, hashed_password)
        )
        user = cursor.fetchone()
        
        conn.close()
        
        return user is not None
    
    def go_to_signup(self):
        self.manager.switch_screen("signup")
    
    def show_dialog(self, title, text):
        """Show a dialog with the given title and text"""
        dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=MDApp.get_running_app().theme_cls.primary_color,
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()

class SignupScreen(MDScreen):
    def on_enter(self):
        # Reset all fields
        self.ids.full_name_field.text = ""
        self.ids.email_field.text = ""
        self.ids.new_username_field.text = ""
        self.ids.new_password_field.text = ""
        self.ids.confirm_password_field.text = ""
    
    def signup(self):
        # Get all fields
        full_name = self.ids.full_name_field.text.strip()
        email = self.ids.email_field.text.strip()
        username = self.ids.new_username_field.text.strip()
        password = self.ids.new_password_field.text.strip()
        confirm_password = self.ids.confirm_password_field.text.strip()
        
        # Validate all fields
        if not full_name or not email or not username or not password or not confirm_password:
            self.show_dialog("Error", "All fields are required")
            return
        
        if password != confirm_password:
            self.show_dialog("Error", "Passwords do not match")
            return
        
        if len(password) < 6:
            self.show_dialog("Error", "Password must be at least 6 characters")
            return
        
        # Basic email validation
        if '@' not in email or '.' not in email:
            self.show_dialog("Error", "Please enter a valid email address")
            return
        
        # Check if username already exists
        if self.username_exists(username):
            self.show_dialog("Error", "Username already exists")
            return
        
        # Create account
        if self.create_account(full_name, email, username, password):
            self.show_dialog("Success", "Account created successfully!")
            Clock.schedule_once(lambda x: self.go_to_login(), 1)
        else:
            self.show_dialog("Error", "Failed to create account")
    
    def username_exists(self, username):
        """Check if username already exists in database"""
        conn = sqlite3.connect('farm_app.db')
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
        count = cursor.fetchone()[0]
        
        conn.close()
        
        return count > 0
    
    def create_account(self, full_name, email, username, password):
        """Create a new user account in the database"""
        try:
            # Hash password for storage
            hashed_password = self.hash_password(password)
            
            conn = sqlite3.connect('farm_app.db')
            cursor = conn.cursor()
            
            # Create users table if not exists
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create predictions table if not exists
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    weather TEXT NOT NULL,
                    soil_type TEXT NOT NULL,
                    crop_type TEXT NOT NULL,
                    fertilizer TEXT NOT NULL,
                    companion_crop TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Insert new user
            cursor.execute(
                "INSERT INTO users (full_name, email, username, password) VALUES (?, ?, ?, ?)",
                (full_name, email, username, hashed_password)
            )
            
            conn.commit()
            conn.close()
            
            return True
        except Exception as e:
            print(f"Error creating account: {e}")
            return False
    
    def hash_password(self, password):
        """Hash password with SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def go_to_login(self):
        self.manager.switch_screen("login")
    
    def show_dialog(self, title, text):
        """Show a dialog with the given title and text"""
        dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDFlatButton(
                    text="OK", 
                    theme_text_color="Custom",
                    text_color=MDApp.get_running_app().theme_cls.primary_color,
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()

class HomeScreen(MDScreen):
    username = StringProperty("")
    
    def on_enter(self):
        # Load user's recent predictions
        self.load_predictions()
    
    def logout(self):
        # Simple animation before logout
        self.manager.switch_screen("login")
    
    def load_predictions(self):
        """Load and display recent predictions for this user"""
        # Clear the list first
        self.ids.prediction_list.clear_widgets()
        
        # Get user ID
        conn = sqlite3.connect('farm_app.db')
        cursor = conn.cursor()
        
        # Get user ID
        cursor.execute("SELECT id FROM users WHERE username = ?", (self.username,))
        user_result = cursor.fetchone()
        
        if not user_result:
            conn.close()
            return
        
        user_id = user_result[0]
        
        # Get recent predictions
        cursor.execute(
            """SELECT crop_type, fertilizer, companion_crop, created_at 
               FROM predictions 
               WHERE user_id = ? 
               ORDER BY created_at DESC 
               LIMIT 10""", 
            (user_id,)
        )
        
        predictions = cursor.fetchall()
        conn.close()
        
        # If no predictions yet, add sample data
        if not predictions:
            sample_data = [
                ("Wheat", "Nitrogen", "Clover", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                ("Rice", "Phosphorus", "Beans", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                ("Corn", "Potassium", "Peas", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            ]
            
            # Add sample predictions to the database
            conn = sqlite3.connect('farm_app.db')
            cursor = conn.cursor()
            
            for crop, fert, companion, date in sample_data:
                cursor.execute(
                    """INSERT INTO predictions 
                       (user_id, weather, soil_type, crop_type, fertilizer, companion_crop) 
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (user_id, "Sunny", "Loam", crop, fert, companion)
                )
            
            conn.commit()
            conn.close()
            
            # Use sample data for display
            predictions = sample_data
        
        # Add predictions to the list
        for crop, fertilizer, companion, date in predictions:
            item = TwoLineAvatarListItem(
                text=f"{crop} - {date.split(' ')[0]}",
                secondary_text=f"Fertilizer: {fertilizer}, Companion: {companion}"
            )
            
            # Add appropriate icon based on crop type
            '''if crop.lower() == "wheat":
                icon = "grain"
            elif crop.lower() == "rice":
                icon = "rice"
            elif crop.lower() == "corn":
                icon = "corn"
            else:
                icon = "seed"
                
            item.add_widget(ImageLeftWidget(icon))'''
            
            self.ids.prediction_list.add_widget(item)

class AppScreenManager(MDScreenManager):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Add all screens
        self.add_widget(SplashScreen())
        self.add_widget(LoginScreen())
        self.add_widget(SignupScreen())
        self.add_widget(HomeScreen())
    
    def switch_screen(self, screen_name, direction='left'):
        self.transition.direction = direction
        self.current = screen_name

class FarmPredictApp(MDApp):
    def build(self):
        # Set app theme
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.primary_hue = "700"
        self.theme_cls.accent_palette = "LightGreen"
        self.theme_cls.theme_style = "Light"
        
        # Load our KV string
        Builder.load_string(KV)
        
        # Initialize the screen manager
        self.screen_manager = AppScreenManager()
        
        return self.screen_manager
    
    def on_start(self):
        # Initialize database
        self.create_tables()
        
        # Start with splash screen
        self.screen_manager.current = "splash"
    
    def create_tables(self):
        """Initialize database tables"""
        conn = sqlite3.connect('farm_app.db')
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                weather TEXT NOT NULL,
                soil_type TEXT NOT NULL,
                crop_type TEXT NOT NULL,
                fertilizer TEXT NOT NULL,
                companion_crop TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def launch_prediction(self):
        """Launch the ML prediction functionality"""
        # Create dialog content
        content = MDBoxLayout(
            orientation='vertical',
            padding="80dp",
            spacing="10dp"
        )
        '''
        self.weather_input = MDTextField(
            hint_text="Weather (e.g., Sunny)",
            helper_text="Enter the current weather condition",
            helper_text_mode="on_focus"
        )
        content.add_widget(self.weather_input)
        
        self.soil_input = MDTextField(
            hint_text="Soil Type (e.g., Loam)",
            helper_text="Enter the type of soil",
            helper_text_mode="on_focus"
        )
        content.add_widget(self.soil_input)
        
        self.crop_input = MDTextField(
            hint_text="Crop Type (e.g., Wheat)",
            helper_text="Enter the crop you want to plant",
            helper_text_mode="on_focus"
        )
        content.add_widget(self.crop_input)'''
        
        # Create the dialog
        self.prediction_dialog = MDDialog(
            title="Enter Prediction Details",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=lambda x: self.prediction_dialog.dismiss()
                ),
                MDFillRoundFlatButton(
                    text="PREDICT",
                    theme_text_color="Custom",
                    md_bg_color=self.theme_cls.primary_color,
                    on_release=self.predict_and_show()
                ),
            ],
        )
        self.prediction_dialog.open()
    
    def predict_and_show(self, *args):
        """Get prediction and show the result"""
        # Get input values
        weather = self.weather_input.text.strip()
        soil_type = self.soil_input.text.strip()
        crop_type = self.crop_input.text.strip()
        
        # Validate inputs
        if not weather or not soil_type or not crop_type:
            self.show_dialog("Error", "Please fill in all the fields.")
            return
        
        # Get prediction (replace with your ML model integration)
        fertilizer, companion_crop = self.get_prediction(weather, soil_type, crop_type)
        
        # Close input dialog
        self.prediction_dialog.dismiss()
        
        # Show result dialog
        result_text = f"Recommended Fertilizer: {fertilizer}\nRecommended Companion Crop: {companion_crop}"
        self.show_dialog("Prediction Result", result_text)
        
        # Save the prediction
        self.save_prediction(weather, soil_type, crop_type, fertilizer, companion_crop)
        self.load_predictions()
    
    def get_prediction(self, weather, soil_type, crop_type):
        """Dummy prediction - replace with your ML model"""
        # Replace this with your actual prediction logic
        # This is just a placeholder
        if crop_type.lower() == "wheat":
            fertilizer = "Nitrogen"
            companion_crop = "Clover"
        elif crop_type.lower() == "rice":
            fertilizer = "Phosphorus"
            companion_crop = "Beans"
        elif crop_type.lower() == "corn":
            fertilizer = "Potassium"
            companion_crop = "Peas"
        else:
            fertilizer = "Balanced NPK"
            companion_crop = "Marigolds"
        
        return fertilizer, companion_crop
    
    def save_prediction(self, weather, soil_type, crop_type, fertilizer, companion_crop):
        """Save the prediction to the database"""
        conn = sqlite3.connect('farm_app.db')
        cursor = conn.cursor()
        
        # Get user ID
        cursor.execute("SELECT id FROM users WHERE username = ?", (self.username,))
        user_result = cursor.fetchone()
        
        if not user_result:
            conn.close()
            return
        
        user_id = user_result[0]
        
        # Insert prediction
        cursor.execute(
            """INSERT INTO predictions 
               (user_id, weather, soil_type, crop_type, fertilizer, companion_crop) 
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, weather, soil_type, crop_type, fertilizer, companion_crop)
        )
        
        conn.commit()
        conn.close()
    
    def show_dialog(self, title, text):
        """Show a dialog with the given title and text"""
        dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()
    
    def open_menu(self):
        """Open side menu (not implemented in this example)"""
        pass

# Run the app
if __name__ == "__main__":
    FarmPredictApp().run()