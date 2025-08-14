# CloudOPS FastAPI Project

## Overview
CloudOPS is a FastAPI application designed for cloud operations management. It provides authentication features, including Google OAuth2 login, and integrates with a PostgreSQL database using SQLModel.

## Project Structure
```
CloudOPS
├── src
│   ├── __init__.py
│   ├── config.py
│   ├── errors.py
│   ├── middleware.py
│   ├── auth
│   │   ├── dependencies.py
│   │   ├── routes.py
│   │   ├── schemas.py
│   │   ├── service.py
│   │   └── utils.py
│   └── db
│       ├── __init__.py
│       ├── main.py
│       └── models.py
├── README.md
```

## Installation
1. Clone the repository:
   ```
   git clone <repository-url>
   cd CloudOPS
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the root directory and add your environment variables:
   ```
   DATABASE_URL=postgresql://user:password@localhost/dbname
   GOOGLE_CLIENT_ID=your_google_client_id
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   SECRET_KEY=your_secret_key
   REDIRECT_URI=http://localhost:8000/auth/google/callback
   ```

## Running the Application
To start the FastAPI application, run:
```
uvicorn src.__init__:app --reload
```

## Usage
- Navigate to `http://localhost:8000/docs` to access the interactive API documentation.
- Use the `/auth/google` endpoint to initiate Google login.
- After successful authentication, you will be redirected back to the application.

## Contributing
Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.