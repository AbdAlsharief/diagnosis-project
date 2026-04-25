#!/usr/bin/env python3
"""
Integration verification script for medical diagnosis application.
Checks that all components are properly wired together.
"""

import os
import re
import json
from pathlib import Path


class IntegrationVerifier:
    """Verifies integration points in the medical diagnosis application."""
    
    def __init__(self):
        self.issues = []
        self.checks_passed = 0
        self.checks_total = 0
    
    def check(self, condition, message):
        """Record a check result."""
        self.checks_total += 1
        if condition:
            self.checks_passed += 1
            print(f"✅ {message}")
        else:
            self.issues.append(message)
            print(f"❌ {message}")
    
    def verify_backend_routes(self):
        """Verify backend routes are properly configured."""
        print("\n=== Backend Routes ===")
        
        main_py = Path("backend/main.py")
        if not main_py.exists():
            self.check(False, "backend/main.py exists")
            return
        
        content = main_py.read_text()
        
        # Check routers are imported
        self.check(
            "from backend.routers import patients, diagnoses" in content,
            "Patient and diagnosis routers imported"
        )
        
        # Check routers are registered
        self.check(
            "app.include_router(patients.router)" in content,
            "Patient router registered"
        )
        self.check(
            "app.include_router(diagnoses.router)" in content,
            "Diagnosis router registered"
        )
        
        # Check CORS middleware
        self.check(
            "CORSMiddleware" in content,
            "CORS middleware configured"
        )
        
        # Check health endpoint
        self.check(
            '@app.get("/health"' in content,
            "Health check endpoint exists"
        )
    
    def verify_frontend_routes(self):
        """Verify frontend routes are properly configured."""
        print("\n=== Frontend Routes ===")
        
        app_jsx = Path("frontend/src/App.jsx")
        if not app_jsx.exists():
            self.check(False, "frontend/src/App.jsx exists")
            return
        
        content = app_jsx.read_text()
        
        # Check all required routes
        routes = [
            ('path="/"', "Login route (/)"),
            ('path="/register"', "Register route (/register)"),
            ('path="/symptoms"', "Symptoms route (/symptoms)"),
            ('path="/result"', "Result route (/result)"),
            ('path="/history"', "History route (/history)"),
        ]
        
        for route_pattern, description in routes:
            self.check(route_pattern in content, description)
        
        # Check ProtectedRoute is used
        self.check(
            "ProtectedRoute" in content,
            "ProtectedRoute component used"
        )
    
    def verify_api_client(self):
        """Verify API client is properly configured."""
        print("\n=== API Client ===")
        
        api_js = Path("frontend/src/services/api.js")
        if not api_js.exists():
            self.check(False, "frontend/src/services/api.js exists")
            return
        
        content = api_js.read_text()
        
        # Check base URL
        self.check(
            "baseURL: 'http://localhost:8000'" in content,
            "API base URL configured"
        )
        
        # Check all API functions
        functions = [
            ("createPatient", "createPatient function"),
            ("getPatients", "getPatients function"),
            ("getPatient", "getPatient function"),
            ("getHistory", "getHistory function"),
            ("submitDiagnosis", "submitDiagnosis function"),
            ("getVisit", "getVisit function"),
        ]
        
        for func_name, description in functions:
            self.check(f"export const {func_name}" in content, description)
        
        # Check error handling interceptor
        self.check(
            "interceptors.response.use" in content,
            "Response interceptor configured"
        )
    
    def verify_localstorage_usage(self):
        """Verify localStorage is used consistently."""
        print("\n=== localStorage Usage ===")
        
        # Check ProtectedRoute
        protected_route = Path("frontend/src/components/ProtectedRoute.jsx")
        if protected_route.exists():
            content = protected_route.read_text()
            self.check(
                "localStorage.getItem('patientId')" in content,
                "ProtectedRoute checks localStorage"
            )
        
        # Check Login page
        login_jsx = Path("frontend/src/pages/Login.jsx")
        if login_jsx.exists():
            content = login_jsx.read_text()
            self.check(
                "localStorage.setItem('patientId'" in content,
                "Login page stores patientId"
            )
        
        # Check Symptoms page
        symptoms_jsx = Path("frontend/src/pages/Symptoms.jsx")
        if symptoms_jsx.exists():
            content = symptoms_jsx.read_text()
            self.check(
                "localStorage.getItem('patientId')" in content,
                "Symptoms page retrieves patientId"
            )
        
        # Check History page
        history_jsx = Path("frontend/src/pages/History.jsx")
        if history_jsx.exists():
            content = history_jsx.read_text()
            self.check(
                "localStorage.getItem('patientId')" in content,
                "History page retrieves patientId"
            )
    
    def verify_loading_states(self):
        """Verify loading states are implemented."""
        print("\n=== Loading States ===")
        
        pages = [
            ("frontend/src/pages/Login.jsx", "Login page"),
            ("frontend/src/pages/Symptoms.jsx", "Symptoms page"),
            ("frontend/src/pages/History.jsx", "History page"),
        ]
        
        for page_path, description in pages:
            page = Path(page_path)
            if page.exists():
                content = page.read_text()
                has_loading_state = "useState" in content and "loading" in content.lower()
                self.check(has_loading_state, f"{description} has loading state")
    
    def verify_error_handling(self):
        """Verify error handling is implemented."""
        print("\n=== Error Handling ===")
        
        # Check backend error handler
        error_handler = Path("backend/middleware/error_handler.py")
        if error_handler.exists():
            content = error_handler.read_text()
            self.check(
                "SQLAlchemyError" in content,
                "Backend handles database errors"
            )
            self.check(
                "HTTPException" in content,
                "Backend handles HTTP exceptions"
            )
        
        # Check frontend error handling
        api_js = Path("frontend/src/services/api.js")
        if api_js.exists():
            content = api_js.read_text()
            self.check(
                "error.response.status" in content or "status" in content,
                "Frontend handles error status codes"
            )
    
    def verify_cors_config(self):
        """Verify CORS configuration."""
        print("\n=== CORS Configuration ===")
        
        config_py = Path("backend/core/config.py")
        if config_py.exists():
            content = config_py.read_text()
            self.check(
                "CORS_ORIGINS" in content,
                "CORS_ORIGINS in configuration"
            )
        
        main_py = Path("backend/main.py")
        if main_py.exists():
            content = main_py.read_text()
            self.check(
                "allow_origins" in content,
                "CORS allow_origins configured"
            )
            self.check(
                "allow_methods" in content,
                "CORS allow_methods configured"
            )
    
    def verify_database_config(self):
        """Verify database configuration."""
        print("\n=== Database Configuration ===")
        
        database_py = Path("backend/database.py")
        if database_py.exists():
            content = database_py.read_text()
            self.check(
                "pool_pre_ping" in content,
                "Database pool_pre_ping configured"
            )
            self.check(
                "utf8mb4" in content,
                "utf8mb4 character set configured"
            )
        
        # Check .env.example for PyMySQL in DATABASE_URL
        env_example = Path("backend/.env.example")
        if env_example.exists():
            content = env_example.read_text()
            self.check(
                "pymysql" in content.lower(),
                "PyMySQL driver configured in DATABASE_URL"
            )
    
    def verify_ai_integration(self):
        """Verify AI service integration."""
        print("\n=== AI Service Integration ===")
        
        ollama_client = Path("backend/services/ollama_client.py")
        if ollama_client.exists():
            content = ollama_client.read_text()
            self.check(
                "temperature" in content.lower(),
                "Temperature configuration present"
            )
            self.check(
                "timeout" in content.lower(),
                "Timeout configuration present"
            )
    
    def run_all_checks(self):
        """Run all verification checks."""
        print("=" * 60)
        print("Medical Diagnosis App - Integration Verification")
        print("=" * 60)
        
        self.verify_backend_routes()
        self.verify_frontend_routes()
        self.verify_api_client()
        self.verify_localstorage_usage()
        self.verify_loading_states()
        self.verify_error_handling()
        self.verify_cors_config()
        self.verify_database_config()
        self.verify_ai_integration()
        
        print("\n" + "=" * 60)
        print(f"Results: {self.checks_passed}/{self.checks_total} checks passed")
        print("=" * 60)
        
        if self.issues:
            print("\n⚠️  Issues found:")
            for issue in self.issues:
                print(f"  - {issue}")
            return False
        else:
            print("\n✅ All integration checks passed!")
            return True


if __name__ == "__main__":
    verifier = IntegrationVerifier()
    success = verifier.run_all_checks()
    exit(0 if success else 1)
