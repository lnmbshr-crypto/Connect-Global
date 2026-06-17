import requests
import sys
from datetime import datetime
import json

class ConnectGlobalAPITester:
    def __init__(self, base_url="https://global-talent-hub-7.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if endpoint else f"{self.api_url}/"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"   Response: {response.text[:100]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")

            self.test_results.append({
                'name': name,
                'method': method,
                'endpoint': endpoint,
                'expected_status': expected_status,
                'actual_status': response.status_code,
                'success': success,
                'response_preview': response.text[:100] if not success else "OK"
            })

            return success, response.json() if success and response.text else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.test_results.append({
                'name': name,
                'method': method,
                'endpoint': endpoint,
                'expected_status': expected_status,
                'actual_status': 'ERROR',
                'success': False,
                'response_preview': str(e)
            })
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_contact_form_submission(self):
        """Test contact form submission"""
        contact_data = {
            "name": "Test User",
            "email": "test@example.com",
            "company": "Test Company",
            "message": "This is a test message for the contact form."
        }
        return self.run_test("Contact Form Submission", "POST", "contact", 200, data=contact_data)

    def test_get_contact_submissions(self):
        """Test getting contact submissions"""
        return self.run_test("Get Contact Submissions", "GET", "contact", 200)

    def test_get_job_listings(self):
        """Test getting job listings"""
        return self.run_test("Get Job Listings", "GET", "jobs", 200)

    def test_get_job_listings_all(self):
        """Test getting all job listings (including inactive)"""
        return self.run_test("Get All Job Listings", "GET", "jobs", 200, params={"active_only": False})

    def test_create_job_listing(self):
        """Test creating a job listing"""
        job_data = {
            "title": "Test Developer Position",
            "company": "Test Tech Corp",
            "location": "Remote (India)",
            "job_type": "Contract",
            "description": "This is a test job posting for API testing purposes.",
            "requirements": ["Python", "FastAPI", "MongoDB", "Testing"],
            "salary_range": "$3000-5000/month"
        }
        return self.run_test("Create Job Listing", "POST", "jobs", 200, data=job_data)

    def test_get_specific_job(self, job_id):
        """Test getting a specific job by ID"""
        return self.run_test(f"Get Job {job_id}", "GET", f"jobs/{job_id}", 200)

    def test_update_job_listing(self, job_id):
        """Test updating a job listing"""
        update_data = {
            "title": "Updated Test Developer Position",
            "salary_range": "$4000-6000/month"
        }
        return self.run_test(f"Update Job {job_id}", "PUT", f"jobs/{job_id}", 200, data=update_data)

    def test_delete_job_listing(self, job_id):
        """Test deleting a job listing"""
        return self.run_test(f"Delete Job {job_id}", "DELETE", f"jobs/{job_id}", 200)

    def test_status_check_creation(self):
        """Test status check creation"""
        status_data = {
            "client_name": "Test Client"
        }
        return self.run_test("Create Status Check", "POST", "status", 200, data=status_data)

    def test_get_status_checks(self):
        """Test getting status checks"""
        return self.run_test("Get Status Checks", "GET", "status", 200)

def main():
    print("🚀 Starting Connect Global API Testing...")
    print("=" * 60)
    
    # Setup
    tester = ConnectGlobalAPITester()
    
    # Test basic endpoints
    print("\n📋 Testing Basic Endpoints...")
    tester.test_root_endpoint()
    
    # Test contact form functionality
    print("\n📧 Testing Contact Form...")
    tester.test_contact_form_submission()
    tester.test_get_contact_submissions()
    
    # Test job listings functionality
    print("\n💼 Testing Job Listings...")
    tester.test_get_job_listings()
    tester.test_get_job_listings_all()
    
    # Test job CRUD operations
    print("\n🔧 Testing Job CRUD Operations...")
    success, job_response = tester.test_create_job_listing()
    
    if success and 'id' in job_response:
        job_id = job_response['id']
        print(f"   Created job with ID: {job_id}")
        
        # Test getting the specific job
        tester.test_get_specific_job(job_id)
        
        # Test updating the job
        tester.test_update_job_listing(job_id)
        
        # Test deleting the job
        tester.test_delete_job_listing(job_id)
    else:
        print("   ⚠️  Skipping job-specific tests due to creation failure")
    
    # Test status check functionality
    print("\n📊 Testing Status Checks...")
    tester.test_status_check_creation()
    tester.test_get_status_checks()
    
    # Print final results
    print("\n" + "=" * 60)
    print(f"📊 Final Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed. Check the details above.")
        print("\nFailed Tests:")
        for result in tester.test_results:
            if not result['success']:
                print(f"   - {result['name']}: {result['response_preview']}")
        return 1

if __name__ == "__main__":
    sys.exit(main())