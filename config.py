"""Central configuration: roles, search keywords, filters."""
import os
from dotenv import load_dotenv

load_dotenv()

ROLES = {
    "1": {"name": "Java Developer", "queries": ["Java Developer C2C", "Java Full Stack C2C", "Spring Boot C2C"]},
    "2": {"name": "Python Developer", "queries": ["Python Developer C2C", "Python Django C2C"]},
    "3": {"name": "Data Scientist", "queries": ["Data Scientist C2C", "Machine Learning Engineer C2C"]},
    "4": {"name": "Business Analyst", "queries": ["Business Analyst C2C", "CRM Analyst C2C"]},
    "5": {"name": "React Developer", "queries": ["React Developer C2C", "Frontend Engineer C2C"]},
}

# Keywords from the task sheet: we EXCLUDE these so we land on real hiring posts
EXCLUDE_TERMS = ["Bench", "Sales", "W2", "Full-Time", "Hotlist"]

# LinkedIn geoUrn for United States
US_GEO_URN = "103644278"

NON_USA_INDICATORS = [
    "india", "pune", "noida", "hyderabad", "bangalore", "bengaluru", "chennai", "mumbai",
    "delhi", "gurgaon", "canada", "toronto", "vancouver", "uk", "london", "australia",
    "dubai", "singapore", "germany", "philippines", "pakistan",
]

US_STATES = (
    "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV "
    "NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC"
).split()

US_CITIES = [
    "dallas", "austin", "houston", "new york", "chicago", "atlanta", "seattle", "san francisco",
    "san jose", "boston", "charlotte", "phoenix", "denver", "san diego", "los angeles", "miami",
    "raleigh", "plano", "irving", "columbus", "philadelphia", "washington",
]

US_TERMS = ["usa", "united states", "u.s.", "us only", "usc", "gc", "h1b", "opt", "cpt", "ead"]

BENCH_PHRASES = [
    "on my bench", "candidate available", "available consultant", "marketing my consultant",
    "hotlist", "my consultant", "available for c2c", "looking for c2c opportunities",
    "bench sales",
]

JD_KEYWORDS = [
    "Java", "Spring Boot", "Microservices", "REST API", "Hibernate", "Kafka", "AWS", "Azure",
    "GCP", "Docker", "Kubernetes", "Jenkins", "PostgreSQL", "MySQL", "MongoDB", "Oracle",
    "Python", "Django", "Flask", "FastAPI", "Pandas", "TensorFlow", "PyTorch", "SQL",
    "React", "Angular", "Node.js", "TypeScript", "JavaScript", "Redux", "GraphQL",
    "Salesforce", "Power BI", "Tableau", "Snowflake", "Spark", "Hadoop", "Airflow",
    "Terraform", "CI/CD", "Git", "Agile", "Scrum", "JIRA", "Business Analysis",
    "Machine Learning", "NLP", "LLM", "Generative AI", "ETL", "Data Modeling",
]

LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL", "")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD", "")
GMAIL_EMAIL = os.getenv("GMAIL_EMAIL", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "")

CANDIDATE = {
    "name": os.getenv("CANDIDATE_NAME", "Candidate Name"),
    "phone": os.getenv("CANDIDATE_PHONE", ""),
    "linkedin": os.getenv("CANDIDATE_LINKEDIN", ""),
    "experience": os.getenv("CANDIDATE_EXPERIENCE", ""),
    "work_auth": os.getenv("CANDIDATE_WORK_AUTH", ""),
    "availability": os.getenv("CANDIDATE_AVAILABILITY", "Immediate"),
}

RESUME_PATH = os.getenv("RESUME_PATH", "resume/resume.pdf")
SESSION_FILE = "session.json"
RECRUITERS_CSV = "recruiters.csv"
HISTORY_CSV = "email_sent_history.csv"
