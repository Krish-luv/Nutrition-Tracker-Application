# Nutrition Tracker

A simple web app to help you track what you eat, how much you drink, and how well you sleep — all in one place.

## What it does

1.You log your meals, water intake, and sleep each day. The app calculates how close you are to your personal daily targets and shows your progress over the past month.
2.Your targets are not generic — they are calculated from your age, weight, height, and goal when you register.

### Features

- Register and login securely
- Search for food by name with autocomplete
- Log meals, water, and sleep
- Personal dashboard with progress bars
- BMI calculated on registration
- Monthly graphs for calories, water, and sleep
- Targets calculated using BMR formula based on your body

#### Built with

- Python and Flask
- MySQL
- HTML, CSS, JavaScript
- Chart.js for graphs

##### How to run it locally

1. Clone the repository.
2. Install dependencies -> pip install -r requirements.txt.
3. Create a `.env` file in the root folder, .env` file is not included for security reasons — create your own.
  
SECRET_KEY=your-secret-key
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=yourpassword
MYSQL_DB=nutrition_tracker/your_db

4. Run `schema.sql` in MySQL Workbench to create the tables
5. Start the app -> python app.py
6. Open your browser and go to `http://127.0.0.1:5000/login'

