import requests

# Set your Weatherstack API key
API_KEY = "8002d2e83779e2427a97cd8eafccef3c"

# Define the base URL for the Weatherstack API
BASE_URL = "http://api.weatherstack.com/current"

def get_weather(location):
    # Parameters for the API request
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

