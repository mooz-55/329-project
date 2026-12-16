# Caden Bayesian Study Planner

COSC 329 Final Project.
Version: Final release

A Python-based study planner that uses Bayesian networks to generate personalized study schedules based on course mastery, exam dates, stress levels, and available study time.

### Requirements
- Python 3.12+
- pip
- Google account (optional, for Google Calendar integration)

### Setup Instructions
1. Clone the repository:
    ```
    git clone https://github.com/mooz-55/329-project.git
    cd 329-project
    ```
2. Create a virtual environment:
    ```
    python -m venv .venv
    ```
3. Activate the virtual environment.
    Windows PowerShell:
    ```
    .venv\Scripts\Activate.ps1
    ```
    macOS/Linux:
    ```
    source .venv/bin/activate
    ```
4. Install dependencies:
    ```
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    ```

### Running the Program
Run the program from the project root:
```
python main.py
```

The main menu provides the following options:

1. Generate a study schedule.
2. Delete TEST calendar events.
3. Delete all planner events.
4. Delete planner events for a selected month.
5. Exit.

When generating a schedule, users select a preset or custom scenario and choose between manual availability and Google Calendar availability.

### Google Calendar Setup

Google Calendar integration requires Google OAuth credentials.

1. Create OAuth credentials for a desktop application through the Google Cloud Console.
2. Download the OAuth client credentials and save the file as credentials.json in the project root.
3. Run the application and select Google Calendar availability.
4. Complete the Google authorization process when prompted.

token.json will be generated after authorization. This will store authorization for subsequent runs.

Google Calendar integration is optional. Manual availability can be used without Google credentials.

### Testing
Run the automated test suite from the project root:
```
python -m pytest
```
The tests cover:

- Bayesian network validity.
- Conditional probability tables sum to 1.
- Valid Bayesian probabilities.
- Expected utility outputs.
- Manual availability generation.
- Schedule placement without overlapping sessions.
- Study schedule generation.

Calendar should be manually tested using a valid Google calendar account.

All preset data is saved in scenarios.py

### Project File Structure

| File | Description |  
|---|---|---|   
| `main.py` | Main program flow. Provides menus and takes user input. |   
| `bayes_network.py` | Defines the Bayesian network and conditional probability tables. |  
| `inference.py` | Performs Bayesian inference for possible actions. |    
| `decision.py` | Calculates expected utility and selects study actions. |    
| `scheduler.py` | Generates study recommendations and study plans. |   
| `scenarios.py` | Stores the preset study scenarios. (Struggling, Average, Advanced) |   
| `availability.py` | Handles manually entered study availability. |  
| `calendar_availability.py` | Retrieves availability from Google Calendar. |  
| `calendar_connector.py` | Handles Google Calendar authentication and connection. |  
| `calendar_events.py` | Creates, previews, and deletes planner calendar events. |    
| `schedule_placement.py` | Places recommended study sessions into available time slots. |    
| `config.py` | Stores program configuration and scheduling limits. |   
| `tests/` | Contains tests for the program. |    
| `requirements.txt` | Lists Python dependencies. |   


### Project Status
The main scheduling functionality, Bayesian decision-making, manual availability, and Google Calendar integration have been implemented.
The project follows the planned architecture of the student inputs, Bayesian inference, expected utility-based decision-making, and study schedule generation as outlined in the weekly plan.
There are no bugs as far as I am aware of.

Manual and automated testing has been performed to verify the program's functionality, both with and without Google Calendar credentials.

### Known Limitations

- The Google Calendar functionality requires users to configure their own OAuth credentials. credentials.json and token.json should not be uploaded to GitHub.
- The program uses a command-line interface, not a graphical frontend.
- The quality of recommendations relies on the quality of the information entered by the user.
- There is no settings configuration option. Values must be manually tweaked in `config.py`