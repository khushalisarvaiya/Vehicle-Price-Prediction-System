# AI Smart City Assistant

An AI-powered Smart City Assistant designed for Valsad District, Gujarat, using Python, Streamlit, FastAPI, SQLite and Generative AI.

## About the Project

AI Smart City Assistant is an intelligent web-based application developed to provide useful city-related information and digital services for people living in Valsad District.

The system helps users find nearby public services, submit complaints, check weather information and interact with an AI-powered chatbot.

It also provides an admin dashboard to manage users, services, complaints and monitor application activities.

## Objectives

- Provide smart digital services for Valsad District.
- Help citizens find important public services.
- Provide AI-powered assistance through a chatbot.
- Allow users to submit and track complaints.
- Provide weather information.
- Manage city services through an admin dashboard.
- Store and manage application data using SQLite.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Frontend web application |
| FastAPI | Backend API development |
| SQLite | Database management |
| Ollama | Running local AI models |
| Llama 3.2 | AI chatbot model |
| Pandas | Data manipulation |
| Requests | API communication |
| Plotly | Interactive charts |
| Folium | Interactive maps |
| Streamlit-Folium | Displaying maps in Streamlit |
| Pydantic | Data validation |

## Main Features

### 1. User Authentication
- User registration
- User login
- Password hashing
- User account management

### 2. AI Chatbot
- AI-powered chatbot using Llama 3.2.
- Local AI model integration through Ollama.
- Provides city-related assistance.
- Supports English, Hindi and Gujarati.

### 3. Smart City Services
- Search public services.
- View service details.
- Find hospitals, police stations, fire stations and other facilities.
- View service locations on interactive maps.

### 4. Complaint Management
- Submit complaints.
- View complaint history.
- Track complaint status.
- Admin can update complaint status and add notes.

### 5. Weather Information
- Fetch weather information using Open-Meteo API.
- Display weather-related information.

### 6. Admin Dashboard
- View registered users.
- Manage user accounts.
- Add, update and delete services.
- Manage citizen complaints.
- View dashboard statistics.
- Monitor chatbot activity and chat history.

## AI and Backend Technologies

**Generative AI:** Llama 3.2

**AI Model Runtime:** Ollama

**Backend Framework:** FastAPI

**Frontend Framework:** Streamlit

**Database:** SQLite

## Database Tables

The application uses SQLite to store information in the following tables:

| Table | Purpose |
|---|---|
| users | Stores user and admin information |
| services | Stores city service details |
| complaints | Stores user complaints |
| chat_history | Stores chatbot conversations |

## Project Architecture

The project follows a frontend-backend architecture.

1. Streamlit provides the user interface.
2. FastAPI handles backend API requests.
3. SQLite stores application data.
4. Ollama runs the local Llama 3.2 AI model.
5. External APIs provide weather information.

## Project Structure

```text
AI-Smart-City-Assistant/
│
├── app.py
├── main.py
├── database.py
├── style.css
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/khushalisarvaiya/AI-Smart-City-Assistant.git
```

### 2. Open the Project Folder

```bash
cd AI-Smart-City-Assistant
```

### 3. Create Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

For Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Required Libraries

```bash
python -m pip install -r requirements.txt
```

### 6. Install and Run Ollama

Install Ollama from:

https://ollama.com/

Pull the Llama 3.2 model:

```bash
ollama pull llama3.2:latest
```

### 7. Start FastAPI Backend

```bash
python -m uvicorn main:app --reload
```

### 8. Start Streamlit Frontend

Open another terminal and run:

```bash
python -m streamlit run app.py
```

## Future Improvements

- Add more smart city services.
- Improve AI chatbot responses.
- Add advanced analytics and reporting.
- Improve security and authentication.
- Deploy the application online.
- Integrate additional public service APIs.

## Author

**Khushali Sarvaiya**

BCA – Artificial Intelligence and Data Analytics

GitHub: [khushalisarvaiya](https://github.com/khushalisarvaiya)

## Project Information

**Project Name:** AI Smart City Assistant

**Domain:** Artificial Intelligence and Smart City Solutions

**Location:** Valsad District, Gujarat, India

**Programming Language:** Python
