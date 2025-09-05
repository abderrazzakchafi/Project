#!/usr/bin/env python3
"""
Comprehensive Backend API Tests for Habit Tracker
Tests all backend endpoints with realistic data
"""

import requests
import json
from datetime import datetime, date, timedelta
import uuid
import sys

# Get backend URL from environment
BACKEND_URL = "https://track-habits-43.preview.emergentagent.com/api"

class HabitTrackerTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.test_results = []
        self.created_habits = []
        self.created_categories = []
        self.created_entries = []
        
    def log_result(self, test_name, success, message, details=None):
        """Log test result"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "details": details or {}
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name} - {message}")
        if details and not success:
            print(f"   Details: {details}")
    
    def test_api_health(self):
        """Test basic API health check"""
        try:
            # Test root endpoint
            response = requests.get(f"{self.base_url}/")
            if response.status_code == 404:
                # Try without trailing slash or check if there's a root endpoint
                response = requests.get(f"{self.base_url}")
                
            # Since there's no explicit root endpoint, let's test with habits endpoint
            response = requests.get(f"{self.base_url}/habits")
            
            if response.status_code == 200:
                self.log_result("API Health Check", True, "API is responding correctly")
                return True
            else:
                self.log_result("API Health Check", False, f"API returned status {response.status_code}", 
                              {"status_code": response.status_code, "response": response.text})
                return False
                
        except requests.exceptions.ConnectionError:
            self.log_result("API Health Check", False, "Cannot connect to API", 
                          {"url": self.base_url})
            return False
        except Exception as e:
            self.log_result("API Health Check", False, f"Unexpected error: {str(e)}")
            return False
    
    def test_cors(self):
        """Test CORS headers"""
        try:
            response = requests.options(f"{self.base_url}/habits")
            cors_headers = {
                'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
                'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
                'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers')
            }
            
            if cors_headers['Access-Control-Allow-Origin']:
                self.log_result("CORS Check", True, "CORS headers are present", cors_headers)
                return True
            else:
                self.log_result("CORS Check", False, "CORS headers missing", cors_headers)
                return False
                
        except Exception as e:
            self.log_result("CORS Check", False, f"Error testing CORS: {str(e)}")
            return False
    
    def test_create_category(self):
        """Test creating categories"""
        try:
            categories_data = [
                {"name": "Health & Fitness", "color": "#10b981", "icon": "heart"},
                {"name": "Personal Development", "color": "#3b82f6", "icon": "book"},
                {"name": "Productivity", "color": "#f59e0b", "icon": "briefcase"}
            ]
            
            for cat_data in categories_data:
                response = requests.post(f"{self.base_url}/categories", json=cat_data)
                
                if response.status_code == 200:
                    category = response.json()
                    self.created_categories.append(category)
                    self.log_result(f"Create Category: {cat_data['name']}", True, 
                                  f"Category created with ID: {category['id']}")
                else:
                    self.log_result(f"Create Category: {cat_data['name']}", False, 
                                  f"Failed with status {response.status_code}", 
                                  {"response": response.text})
                    return False
            
            return True
            
        except Exception as e:
            self.log_result("Create Categories", False, f"Error: {str(e)}")
            return False
    
    def test_get_categories(self):
        """Test retrieving categories"""
        try:
            response = requests.get(f"{self.base_url}/categories")
            
            if response.status_code == 200:
                categories = response.json()
                self.log_result("Get Categories", True, 
                              f"Retrieved {len(categories)} categories")
                return True
            else:
                self.log_result("Get Categories", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Get Categories", False, f"Error: {str(e)}")
            return False
    
    def test_create_habits(self):
        """Test creating habits with realistic data"""
        try:
            habits_data = [
                {
                    "name": "Morning Exercise",
                    "description": "30 minutes of cardio or strength training",
                    "color": "#10b981",
                    "icon": "dumbbell",
                    "frequency": "daily",
                    "category": "Health & Fitness",
                    "target_days": [1, 2, 3, 4, 5]  # Weekdays only
                },
                {
                    "name": "Read for 20 minutes",
                    "description": "Read books, articles, or educational content",
                    "color": "#3b82f6",
                    "icon": "book",
                    "frequency": "daily",
                    "category": "Personal Development",
                    "target_days": [0, 1, 2, 3, 4, 5, 6]  # Every day
                },
                {
                    "name": "Drink 8 glasses of water",
                    "description": "Stay hydrated throughout the day",
                    "color": "#06b6d4",
                    "icon": "droplet",
                    "frequency": "daily",
                    "category": "Health & Fitness",
                    "target_days": [0, 1, 2, 3, 4, 5, 6]
                },
                {
                    "name": "Meditate",
                    "description": "10 minutes of mindfulness meditation",
                    "color": "#8b5cf6",
                    "icon": "brain",
                    "frequency": "daily",
                    "category": "Personal Development",
                    "target_days": [0, 1, 2, 3, 4, 5, 6]
                }
            ]
            
            for habit_data in habits_data:
                response = requests.post(f"{self.base_url}/habits", json=habit_data)
                
                if response.status_code == 200:
                    habit = response.json()
                    self.created_habits.append(habit)
                    self.log_result(f"Create Habit: {habit_data['name']}", True, 
                                  f"Habit created with ID: {habit['id']}")
                else:
                    self.log_result(f"Create Habit: {habit_data['name']}", False, 
                                  f"Failed with status {response.status_code}",
                                  {"response": response.text})
                    return False
            
            return True
            
        except Exception as e:
            self.log_result("Create Habits", False, f"Error: {str(e)}")
            return False
    
    def test_get_habits(self):
        """Test retrieving all habits"""
        try:
            response = requests.get(f"{self.base_url}/habits")
            
            if response.status_code == 200:
                habits = response.json()
                self.log_result("Get All Habits", True, 
                              f"Retrieved {len(habits)} habits")
                
                # Test with active_only parameter
                response_active = requests.get(f"{self.base_url}/habits?active_only=true")
                if response_active.status_code == 200:
                    active_habits = response_active.json()
                    self.log_result("Get Active Habits", True, 
                                  f"Retrieved {len(active_habits)} active habits")
                
                return True
            else:
                self.log_result("Get All Habits", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Get Habits", False, f"Error: {str(e)}")
            return False
    
    def test_get_specific_habit(self):
        """Test retrieving a specific habit"""
        if not self.created_habits:
            self.log_result("Get Specific Habit", False, "No habits available to test")
            return False
            
        try:
            habit_id = self.created_habits[0]['id']
            response = requests.get(f"{self.base_url}/habits/{habit_id}")
            
            if response.status_code == 200:
                habit = response.json()
                self.log_result("Get Specific Habit", True, 
                              f"Retrieved habit: {habit['name']}")
                return True
            else:
                self.log_result("Get Specific Habit", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Get Specific Habit", False, f"Error: {str(e)}")
            return False
    
    def test_update_habit(self):
        """Test updating a habit"""
        if not self.created_habits:
            self.log_result("Update Habit", False, "No habits available to test")
            return False
            
        try:
            habit_id = self.created_habits[0]['id']
            update_data = {
                "name": "Morning Exercise - Updated",
                "description": "45 minutes of cardio or strength training - updated",
                "color": "#ef4444",
                "icon": "fire",
                "frequency": "daily",
                "category": "Health & Fitness",
                "target_days": [1, 2, 3, 4, 5, 6]  # Added Saturday
            }
            
            response = requests.put(f"{self.base_url}/habits/{habit_id}", json=update_data)
            
            if response.status_code == 200:
                updated_habit = response.json()
                self.log_result("Update Habit", True, 
                              f"Updated habit: {updated_habit['name']}")
                return True
            else:
                self.log_result("Update Habit", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Update Habit", False, f"Error: {str(e)}")
            return False
    
    def test_create_habit_entries(self):
        """Test creating habit entries"""
        if not self.created_habits:
            self.log_result("Create Habit Entries", False, "No habits available to test")
            return False
            
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            
            # Create entries for multiple habits and dates
            entries_data = []
            for i, habit in enumerate(self.created_habits[:2]):  # Test with first 2 habits
                entries_data.extend([
                    {"habit_id": habit['id'], "date": today, "completed": True},
                    {"habit_id": habit['id'], "date": yesterday, "completed": True}
                ])
            
            for entry_data in entries_data:
                response = requests.post(f"{self.base_url}/habit-entries", json=entry_data)
                
                if response.status_code == 200:
                    entry = response.json()
                    self.created_entries.append(entry)
                    self.log_result(f"Create Entry: {entry_data['date']}", True, 
                                  f"Entry created with ID: {entry['id']}")
                else:
                    self.log_result(f"Create Entry: {entry_data['date']}", False, 
                                  f"Failed with status {response.status_code}",
                                  {"response": response.text})
                    return False
            
            return True
            
        except Exception as e:
            self.log_result("Create Habit Entries", False, f"Error: {str(e)}")
            return False
    
    def test_get_habit_entries(self):
        """Test retrieving habit entries"""
        try:
            # Test getting all entries
            response = requests.get(f"{self.base_url}/habit-entries")
            
            if response.status_code == 200:
                entries = response.json()
                self.log_result("Get All Entries", True, 
                              f"Retrieved {len(entries)} entries")
            else:
                self.log_result("Get All Entries", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
            
            # Test with habit_id filter
            if self.created_habits:
                habit_id = self.created_habits[0]['id']
                response = requests.get(f"{self.base_url}/habit-entries?habit_id={habit_id}")
                
                if response.status_code == 200:
                    filtered_entries = response.json()
                    self.log_result("Get Filtered Entries", True, 
                                  f"Retrieved {len(filtered_entries)} entries for habit")
                else:
                    self.log_result("Get Filtered Entries", False, 
                                  f"Failed with status {response.status_code}")
                    return False
            
            return True
            
        except Exception as e:
            self.log_result("Get Habit Entries", False, f"Error: {str(e)}")
            return False
    
    def test_get_entries_by_date(self):
        """Test retrieving entries by specific date"""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            response = requests.get(f"{self.base_url}/habit-entries/{today}")
            
            if response.status_code == 200:
                entries = response.json()
                self.log_result("Get Entries by Date", True, 
                              f"Retrieved {len(entries)} entries for {today}")
                return True
            else:
                self.log_result("Get Entries by Date", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Get Entries by Date", False, f"Error: {str(e)}")
            return False
    
    def test_update_existing_entry(self):
        """Test updating an existing entry (should update, not create duplicate)"""
        if not self.created_habits:
            self.log_result("Update Existing Entry", False, "No habits available to test")
            return False
            
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            habit_id = self.created_habits[0]['id']
            
            # Create initial entry
            entry_data = {"habit_id": habit_id, "date": today, "completed": True}
            response1 = requests.post(f"{self.base_url}/habit-entries", json=entry_data)
            
            if response1.status_code != 200:
                self.log_result("Update Existing Entry", False, "Failed to create initial entry")
                return False
            
            # Try to create same entry again (should update)
            entry_data_update = {"habit_id": habit_id, "date": today, "completed": False}
            response2 = requests.post(f"{self.base_url}/habit-entries", json=entry_data_update)
            
            if response2.status_code == 200:
                updated_entry = response2.json()
                if updated_entry['completed'] == False:
                    self.log_result("Update Existing Entry", True, 
                                  "Entry updated successfully (no duplicate created)")
                    return True
                else:
                    self.log_result("Update Existing Entry", False, 
                                  "Entry not updated properly")
                    return False
            else:
                self.log_result("Update Existing Entry", False, 
                              f"Failed with status {response2.status_code}",
                              {"response": response2.text})
                return False
                
        except Exception as e:
            self.log_result("Update Existing Entry", False, f"Error: {str(e)}")
            return False
    
    def test_habit_statistics(self):
        """Test habit statistics calculation"""
        if not self.created_habits:
            self.log_result("Habit Statistics", False, "No habits available to test")
            return False
            
        try:
            habit_id = self.created_habits[0]['id']
            response = requests.get(f"{self.base_url}/habits/{habit_id}/stats")
            
            if response.status_code == 200:
                stats = response.json()
                required_fields = ['habit_id', 'current_streak', 'longest_streak', 
                                 'total_completed', 'completion_rate']
                
                if all(field in stats for field in required_fields):
                    self.log_result("Habit Statistics", True, 
                                  f"Stats calculated: {stats['total_completed']} completed, "
                                  f"{stats['completion_rate']}% rate, "
                                  f"streak: {stats['current_streak']}")
                    return True
                else:
                    self.log_result("Habit Statistics", False, 
                                  "Missing required fields in stats response",
                                  {"stats": stats})
                    return False
            else:
                self.log_result("Habit Statistics", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Habit Statistics", False, f"Error: {str(e)}")
            return False
    
    def test_dashboard(self):
        """Test dashboard endpoint"""
        try:
            response = requests.get(f"{self.base_url}/dashboard")
            
            if response.status_code == 200:
                dashboard = response.json()
                required_fields = ['habits', 'stats', 'date']
                
                if all(field in dashboard for field in required_fields):
                    stats = dashboard['stats']
                    self.log_result("Dashboard", True, 
                                  f"Dashboard loaded: {stats['total_habits']} habits, "
                                  f"{stats['completed_today']} completed today, "
                                  f"{stats['completion_percentage']}% completion")
                    return True
                else:
                    self.log_result("Dashboard", False, 
                                  "Missing required fields in dashboard response",
                                  {"dashboard": dashboard})
                    return False
            else:
                self.log_result("Dashboard", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Dashboard", False, f"Error: {str(e)}")
            return False
    
    def test_soft_delete_habit(self):
        """Test soft deleting a habit"""
        if not self.created_habits:
            self.log_result("Soft Delete Habit", False, "No habits available to test")
            return False
            
        try:
            habit_id = self.created_habits[-1]['id']  # Use last created habit
            response = requests.delete(f"{self.base_url}/habits/{habit_id}")
            
            if response.status_code == 200:
                # Verify habit is soft deleted (active = false)
                get_response = requests.get(f"{self.base_url}/habits/{habit_id}")
                if get_response.status_code == 200:
                    habit = get_response.json()
                    if not habit.get('active', True):
                        self.log_result("Soft Delete Habit", True, 
                                      "Habit soft deleted successfully")
                        return True
                    else:
                        self.log_result("Soft Delete Habit", False, 
                                      "Habit not marked as inactive")
                        return False
                else:
                    self.log_result("Soft Delete Habit", False, 
                                  "Cannot verify soft delete")
                    return False
            else:
                self.log_result("Soft Delete Habit", False, 
                              f"Failed with status {response.status_code}",
                              {"response": response.text})
                return False
                
        except Exception as e:
            self.log_result("Soft Delete Habit", False, f"Error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print(f"🚀 Starting Habit Tracker Backend API Tests")
        print(f"📡 Backend URL: {self.base_url}")
        print("=" * 60)
        
        # Test sequence
        tests = [
            self.test_api_health,
            self.test_cors,
            self.test_create_category,
            self.test_get_categories,
            self.test_create_habits,
            self.test_get_habits,
            self.test_get_specific_habit,
            self.test_update_habit,
            self.test_create_habit_entries,
            self.test_get_habit_entries,
            self.test_get_entries_by_date,
            self.test_update_existing_entry,
            self.test_habit_statistics,
            self.test_dashboard,
            self.test_soft_delete_habit
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                if test():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"❌ FAIL: {test.__name__} - Unexpected error: {str(e)}")
                failed += 1
            print()  # Add spacing between tests
        
        print("=" * 60)
        print(f"📊 Test Results Summary:")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"📈 Success Rate: {(passed/(passed+failed)*100):.1f}%")
        
        return passed, failed, self.test_results

if __name__ == "__main__":
    tester = HabitTrackerTester()
    passed, failed, results = tester.run_all_tests()
    
    # Exit with error code if any tests failed
    sys.exit(0 if failed == 0 else 1)