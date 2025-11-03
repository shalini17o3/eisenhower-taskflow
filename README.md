# 🧠 Eisenhower TaskFlow

**Eisenhower TaskFlow** is a productivity web application built with **Flask** that helps you organize your tasks using the **Eisenhower Matrix** — prioritizing tasks based on urgency and importance.

This project demonstrates modern full-stack development with secure authentication, responsive UI, and containerized deployment using Docker.

---

## 🚀 Features

- 🔐 **JWT Authentication** (HttpOnly cookies for secure login)
- 🛡️ **CSRF Protection** for all state-changing requests
- 📊 **Eisenhower Matrix UI** for visual task management
- 🗄️ **MySQL Database Integration**
- 🌐 **Responsive Frontend** (HTML, CSS, JS)
- 🐳 **Dockerized for easy deployment**

---

## 🏗️ Project Structure

eisenhower-taskflow/
│
├── app/
│ ├── init.py
│ ├── auth/
│ ├── matrix/
│ ├── static/
│ └── templates/
│
├── requirements.txt
├── schema.sql
├── Dockerfile
├── .env.example
└── README.md


## ⚙️ Environment Variables

Before running the app, create a `.env` file based on the provided `.env.example`:

```bash
SECRET_KEY=your_secret_key
DB_HOST=db
DB_USER=root
DB_PASSWORD=rootpassword
DB_NAME=taskflow_db

Database Setup

The project includes a schema.sql file that initializes the MySQL database structure.

When you run the app with Docker, this file will be automatically imported into the MySQL container on startup.

Run with Docker
Clone the Repository
git clone https://github.com/yourusername/eisenhower-taskflow.git
cd eisenhower-taskflow

Build and Run with Docker Compose
docker-compose up --build


The app will be available at:
http://localhost:5000

If Running Without Docker

Make sure you have:

Python 3.10+

MySQL server running

.env configured

Then:

pip install -r requirements.txt
flask run


Tech Stack
Layer	Technology
Backend	Flask (Python)
Frontend	HTML, CSS, JS
Database	MySQL
Authentication	JWT (Secure Cookies)
Deployment	Docker

Example Commands

Rebuild Docker image:

docker build -t eisenhower-taskflow .


Run locally:

docker run -p 5000:5000 eisenhower-taskflow


Access the web app at http://localhost:5000

🧱 Future Improvements

Task analytics dashboard

Team collaboration features

Docker Compose with Nginx reverse proxy

Role-based access control
