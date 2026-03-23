# Setup Guide for Todo App
## Introduction
This is a REST API for managing todo items. The application uses FastAPI as the web framework, Supabase as the database, and JWT for authentication.

## Prerequisites
- Python 3.9 or higher
- pip 22.0 or higher
- A Supabase instance
- A code editor or IDE

## Installation
1. Clone the repository using the following command:
   ```bash
git clone https://github.com/your-username/todo-app.git
```
2. Navigate to the project directory:
   ```bash
cd todo-app
```
3. Create a new virtual environment:
   ```bash
python -m venv venv
```
4. Activate the virtual environment:
   - On Windows:
     ```bash
venv\Scripts\activate
```
   - On Linux or macOS:
     ```bash
source venv/bin/activate
```
5. Install the required dependencies:
   ```bash
pip install -r requirements.txt
```

## Environment Variables
Create a new file named `.env` in the project root directory and add the following environment variables:
- `SUPABASE_URL`: The URL of your Supabase instance
- `SUPABASE_KEY`: The key for your Supabase instance
- `JWT_SECRET_KEY`: A secret key for JWT authentication
- `JWT_ALGORITHM`: The algorithm used for JWT authentication (e.g., HS256)

Example:
```makefile
SUPABASE_URL=https://your-supabase-instance.supabase.co
SUPABASE_KEY=your-supabase-key
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256
```

## Running the Application
1. Start the application using the following command:
   ```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
2. The application will be available at `http://localhost:8000`.

## API Endpoints
The API endpoints are documented using Swagger and can be accessed at `http://localhost:8000/docs`.

## Contributing
Contributions are welcome. Please submit a pull request with your changes and a brief description of what you've added or fixed.

## License
This project is licensed under the MIT License. See the LICENSE file for details.