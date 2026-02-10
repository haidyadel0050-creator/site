# Bilingual Data Analyst Portfolio

A high-end, bilingual (English/Arabic) portfolio website with a secure admin dashboard.

## Features
- **Bilingual Interface**: Seamless toggle between English (LTR) and Arabic (RTL).
- **Secure Admin Panel**: Manage projects, update credentials securely.
- **Dynamic Content**: Add/Edit/Delete projects from the dashboard.
- **Responsive Design**: Modern UI with animations and mobile support.

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *(Or run `setup.bat` on Windows)*

2. **Run the Application**:
   ```bash
   python app.py
   ```

3. **Access the Admin Panel**:
   - Go to `/admin/login`
   - Default Credentials:
     - Username: `admin`
     - Password: `admin123`
   - **IMPORTANT**: Change these credentials immediately after logging in via the Settings page.

## Project Structure
- `app.py`: Main Flask application.
- `models.py`: Database models.
- `templates/`: HTML templates.
- `static/`: CSS, JS, and images.
- `instance/`: SQLite database (created on first run).
