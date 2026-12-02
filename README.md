# KeywordWriter AI 🤖

### AI-Powered Keyword and Content Generation Web Application

KeywordWriter AI is an AI-powered web application designed to help users generate relevant keywords, ideas, and content using artificial intelligence. The application provides a simple and user-friendly interface where users can interact with AI to improve their content creation process.

The project is developed using Flask, Python, HTML, CSS, JavaScript, and Google's Gemini AI API.

---

## 📌 Project Description

KeywordWriter AI is a web-based application that uses Artificial Intelligence to assist users in generating useful keywords and content based on their input.

The application allows users to enter a topic or prompt and receive AI-generated responses. It also includes Anand AI, an AI assistant that allows users to interact with the application through a conversational interface.

The main objective of this project is to make keyword research and content generation easier, faster, and more accessible.

---

## 🎯 Problem Statement

Creating relevant keywords and useful content manually can be time-consuming.

Users often face difficulties in identifying suitable keywords, generating content ideas, and organizing their content creation process.

KeywordWriter AI addresses these problems by integrating an AI model into a web application that generates relevant responses based on user input.

---

## 🎯 Objectives

- To develop an AI-powered keyword generation application.
- To provide an easy-to-use and responsive user interface.
- To integrate Google's Gemini AI API.
- To develop a conversational AI assistant named Anand AI.
- To implement user registration and login functionality.
- To provide secure user authentication and session management.
- To store and retrieve user data using an online database.
- To develop a practical and functional full-stack web application.

---

## ✨ Project Features

### 1. User Authentication
- User registration.
- User login.
- Forgot password functionality.
- Password reset functionality.
- Session management.
- Secure access to user-specific features.

### 2. Keyword Writer AI
- Generate keywords based on user input.
- Generate content ideas.
- Provide AI-generated responses.
- Simple and user-friendly interface.

### 3. Anand AI
- AI-powered conversational assistant.
- Interactive chat interface.
- Ask questions and receive AI-generated answers.
- Chat history management.
- Start a new conversation.
- Regenerate AI responses.

### 4. User Interface
- Modern and professional design.
- Responsive layout.
- Dashboard navigation.
- Home and About pages.
- User-friendly application interface.

### 5. File Upload
- Upload supported documents and images.
- Use uploaded content as input where supported.
- Maximum upload size: 15 MB.

### 6. AI Integration
- Integration with Google's Gemini AI API.
- Server-side AI request processing.
- Environment-based API configuration.
- Error handling for AI API failures.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python |
| Web Framework | Flask |
| AI Model | Google Gemini |
| AI Integration | Google Gen AI SDK |
| Database | Supabase PostgreSQL |
| Authentication | Flask-based authentication |
| Version Control | Git |
| Source Code Hosting | GitHub |
| Deployment | Render |

---

## 🖥️ Frontend Architecture

The frontend is developed using HTML, CSS, and JavaScript.

### Frontend Technologies
- HTML5 for page structure.
- CSS3 for styling and responsive design.
- JavaScript for interactive functionality.
- Jinja2 templates for dynamic page rendering.

### Frontend Components
- Home Page
- Login Page
- Registration Page
- Forgot Password Page
- Reset Password Page
- Dashboard
- Keyword Writer AI
- Anand AI
- About Page

The frontend communicates with the Flask backend through HTTP requests and form submissions.

---

## ⚙️ Backend Architecture

The backend is developed using Python and Flask.

Flask handles application routing, authentication, database operations, file uploads, and AI API integration.

### Backend Responsibilities

- Handle user registration and login.
- Manage user sessions.
- Validate user input.
- Process keyword generation requests.
- Process Anand AI chat requests.
- Communicate with the Gemini AI API.
- Connect to the Supabase PostgreSQL database.
- Store and retrieve application data.
- Handle errors and API failures.

### Backend Architecture Flow

User  
↓  
Frontend Interface  
↓  
Flask Backend  
↓  
Authentication and Validation  
↓  
Supabase PostgreSQL Database / Gemini AI API  
↓  
Response to Frontend  
↓  
Display Result to User

---

## 🗄️ Supabase Database Integration

Supabase PostgreSQL is the required online database platform for this project.

The application must connect to the Supabase cloud database to store and retrieve user information and application data.

### Database Platform

Supabase PostgreSQL

Official Documentation:

https://supabase.com/docs

### Database Tables

The following tables are planned for the application.

#### 1. users

| Column | Description |
|---|---|
| id | Unique user identifier |
| username | Username of the user |
| email | User email address |
| password_hash | Securely stored password hash |
| created_at | Account creation date |

#### 2. chat_history

| Column | Description |
|---|---|
| id | Unique chat record identifier |
| user_id | Reference to the user |
| conversation_id | Conversation identifier |
| message | User or AI message |
| role | Message role |
| created_at | Message timestamp |

#### 3. keyword_history

| Column | Description |
|---|---|
| id | Unique record identifier |
| user_id | Reference to the user |
| input_topic | User-provided topic |
| generated_keywords | AI-generated keywords |
| created_at | Generation timestamp |

### Database Operations

The application uses database operations such as:

- INSERT – Store user and application data.
- SELECT – Retrieve user and application data.
- UPDATE – Update existing records.
- DELETE – Delete records where applicable.

**Note:** The above schema represents the proposed database structure. The actual table names and columns must match the Supabase database implemented in the application.

---

## 🔐 Authentication and Authorization

The application provides user authentication through registration and login functionality.

### Authentication Features

- User registration.
- User login.
- Password hashing.
- Session management.
- User-specific data access.
- Logout functionality.

### Security Measures

- Passwords should never be stored as plain text.
- User input must be validated.
- Database access must be properly secured.
- API keys must be stored in environment variables.
- Users should access only their own private data.

Supabase Row Level Security (RLS) should be configured wherever applicable to protect user-specific records.

---

## 🤖 AI Integration Details

KeywordWriter AI is an AI Integration-Based Project.

The application integrates Google's Gemini AI model through an online API.

### AI Provider

Google

### AI Model

Google Gemini

The model name and version are configured through the `GEMINI_MODEL` environment variable.

### AI Integration Type

Online AI API Integration

### AI SDK

Google Gen AI SDK for Python

### AI Features

- Keyword generation.
- Content idea generation.
- AI-powered question answering.
- Conversational AI through Anand AI.

### AI Integration Architecture

User enters a prompt  
↓  
Frontend sends the request to Flask  
↓  
Flask validates the input  
↓  
Backend sends the prompt to Gemini API  
↓  
Gemini generates a response  
↓  
Flask receives the response  
↓  
Frontend displays the generated content

### API Documentation

Google Gemini API Documentation:

https://ai.google.dev/gemini-api/docs

Google Gen AI SDK for Python:

https://github.com/googleapis/python-genai

### Sample Input

Generate keywords for a website about artificial intelligence.

### Sample Output

- Artificial Intelligence
- Machine Learning
- AI Applications
- Generative AI
- Deep Learning
- AI Tools
- Neural Networks

The actual output may vary depending on the AI model response.

---

## 🔗 API Endpoints

The Flask backend handles application requests through its routes.

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Display the home page |
| `/login` | GET / POST | User login |
| `/register` | GET / POST | User registration |
| `/dashboard` | GET | Display user dashboard |
| `/about` | GET | Display About page |
| `/forgot-password` | GET / POST | Password recovery |
| `/reset-password` | GET / POST | Reset password |
| `/keyword-writer` | GET / POST | Keyword generation interface |
| `/anand-ai` | GET / POST | Anand AI interface |

**Note:** Update this table if the actual route names or HTTP methods in `app.py` are different.

---

## 📁 Project Folder Structure

```text
KeywordWriter_AI/
│
├── app.py
├── requirements.txt
├── render.yaml
├── README.md
├── .env
├── .gitignore
│
├── templates/
│   ├── home.html
│   ├── about.html
│   ├── dashboard.html
│   ├── auth.html
│   ├── anand_ai.html
│   ├── forgot.html
│   └── reset.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── database/
    └── schema.sql
```

The folder structure may vary depending on the final implementation.

---

## 🚀 Installation and Setup

Follow these steps to run the project locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/vijayanandreddy0106/KeywordWriter-AI.git
```

### Step 2: Navigate to the Project Folder

```bash
cd KeywordWriter-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project directory.

Add the required configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_gemini_model_name

SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_key

SECRET_KEY=your_secret_key
```

Replace the placeholder values with your actual credentials.

### Step 7: Run the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

---

## 🔑 Environment Variables

| Variable | Description |
|---|---|
| GEMINI_API_KEY | Google Gemini API key |
| GEMINI_MODEL | Gemini model name |
| SUPABASE_URL | Supabase project URL |
| SUPABASE_KEY | Supabase API key |
| SECRET_KEY | Flask secret key |

Never upload your `.env` file or secret credentials to GitHub.

---

## 📸 Application Screenshots

### Home Page

Add your home page screenshot here.

```markdown
![KeywordWriter AI Home Page](screenshots/home.png)
```

### Login Page

```markdown
![Login Page](screenshots/login.png)
```

### Dashboard

```markdown
![Dashboard](screenshots/dashboard.png)
```

### Keyword Writer AI

```markdown
![Keyword Writer AI](screenshots/keyword-writer.png)
```

### Anand AI

```markdown
![Anand AI](screenshots/anand-ai.png)
```

---

## 🌐 Deployment

The application is deployed using Render.

### Deployment Platform

Render

Live Application:

https://keywordwriter-ai.onrender.com

### Deployment Process

1. Push the project source code to GitHub.
2. Connect the GitHub repository to Render.
3. Configure the required environment variables.
4. Install dependencies using `requirements.txt`.
5. Start the Flask application using the configured start command.
6. Deploy the application.
7. Test the application after deployment.

---

## 🔮 Future Enhancements

- Improve AI-generated keyword accuracy.
- Add advanced keyword filtering.
- Add keyword export functionality.
- Improve chat history management.
- Add additional AI writing tools.
- Improve application performance.
- Add more user personalization features.
- Enhance mobile application experience.

---

## 📚 References and Documentation

- Flask Documentation: https://flask.palletsprojects.com/
- Google Gemini API: https://ai.google.dev/gemini-api/docs
- Google Gen AI Python SDK: https://github.com/googleapis/python-genai
- Supabase Documentation: https://supabase.com/docs
- PostgreSQL Documentation: https://www.postgresql.org/docs/
- Python Documentation: https://docs.python.org/3/
- GitHub Documentation: https://docs.github.com/
- Render Documentation: https://render.com/docs

---

## 👨‍💻 Developer

**Vijayanand Reddy**

B.Tech – Computing and Data Science

Sai University, Chennai

GitHub:

https://github.com/vijayanandreddy0106

---

## 📄 License

This project is developed for academic purposes as part of the Web Technology Capstone Project.

---

**KeywordWriter AI – Making Keyword Generation and AI Content Creation Easier.**
