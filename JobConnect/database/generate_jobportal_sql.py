import random
import faker

fake = faker.Faker()

sql_lines = []

# Schema
schema = """
-- Job Portal Database Schema (Consistent Version)

DROP DATABASE IF EXISTS jobportal;
CREATE DATABASE jobportal;
USE jobportal;

-- Users table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('seeker', 'employer', 'admin') NOT NULL,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Companies table
CREATE TABLE companies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    logo VARCHAR(255),
    location VARCHAR(200),
    website VARCHAR(255),
    employer_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Jobs table
CREATE TABLE jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    location VARCHAR(200) NOT NULL,
    salary VARCHAR(100),
    job_type ENUM('full-time', 'part-time', 'contract', 'internship') DEFAULT 'full-time',
    category VARCHAR(100),
    requirements TEXT,
    company_id INT,
    posted_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('active', 'inactive', 'closed') DEFAULT 'active',
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
);

-- Applications table
CREATE TABLE applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_id INT NOT NULL,
    seeker_id INT NOT NULL,
    resume VARCHAR(255),
    cover_letter TEXT,
    status ENUM('pending', 'reviewed', 'shortlisted', 'rejected', 'hired') DEFAULT 'pending',
    applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (seeker_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_application (job_id, seeker_id)
);

-- Saved Jobs table
CREATE TABLE saved_jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_id INT NOT NULL,
    seeker_id INT NOT NULL,
    saved_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (seeker_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_saved_job (job_id, seeker_id)
);

-- Insert default admin user
INSERT INTO users (id, name, email, password, role)
VALUES (0, 'Admin', 'admin@jobportal.com', 'admin123', 'admin');
"""
sql_lines.append(schema)

# Users
seeker_ids = []
employer_ids = []
for i in range(1, 151):
    name = fake.name().replace("'", "''")
    email = f"user{i}@example.com"
    password = "password123"
    role = "seeker" if i <= 100 else "employer"
    phone = fake.phone_number()
    sql_lines.append(
        f"INSERT INTO users (id, name, email, password, role, phone) "
        f"VALUES ({i}, '{name}', '{email}', '{password}', '{role}', '{phone}');"
    )
    if role == "seeker":
        seeker_ids.append(i)
    else:
        employer_ids.append(i)

# Companies
company_ids = []
for idx, employer_id in enumerate(employer_ids, start=1):
    cname = fake.company().replace("'", "''")
    desc = fake.text(max_nb_chars=200).replace("'", "''")
    location = fake.city()
    website = f"http://{cname.replace(' ', '').lower()}.com"
    sql_lines.append(
        f"INSERT INTO companies (id, name, description, location, website, employer_id) "
        f"VALUES ({idx}, '{cname}', '{desc}', '{location}', '{website}', {employer_id});"
    )
    company_ids.append(idx)

# Jobs
job_ids = []
job_types = ['full-time', 'part-time', 'contract', 'internship']
categories = ['IT', 'Finance', 'Healthcare', 'Education', 'Engineering', 'Sales']
for i in range(1, 501):
    title = fake.job().replace("'", "''")
    desc = fake.text(max_nb_chars=300).replace("'", "''")
    location = fake.city()
    salary = f"${random.randint(30000,120000)}"
    job_type = random.choice(job_types)
    category = random.choice(categories)
    requirements = fake.sentence(nb_words=12).replace("'", "''")
    company_id = random.choice(company_ids)
    sql_lines.append(
        f"INSERT INTO jobs (id, title, description, location, salary, job_type, category, requirements, company_id) "
        f"VALUES ({i}, '{title}', '{desc}', '{location}', '{salary}', '{job_type}', '{category}', '{requirements}', {company_id});"
    )
    job_ids.append(i)

# Applications
for i in range(1, 1001):
    job_id = random.choice(job_ids)
    seeker_id = random.choice(seeker_ids)
    resume = f"resume_{seeker_id}.pdf"
    cover_letter = fake.text(max_nb_chars=150).replace("'", "''")
    status = random.choice(['pending', 'reviewed', 'shortlisted', 'rejected', 'hired'])
    sql_lines.append(
        f"INSERT IGNORE INTO applications (job_id, seeker_id, resume, cover_letter, status) "
        f"VALUES ({job_id}, {seeker_id}, '{resume}', '{cover_letter}', '{status}');"
    )

# Saved Jobs
for i in range(1, 301):
    job_id = random.choice(job_ids)
    seeker_id = random.choice(seeker_ids)
    sql_lines.append(
        f"INSERT IGNORE INTO saved_jobs (job_id, seeker_id) VALUES ({job_id}, {seeker_id});"
    )

# Save file
with open("jobportal_consistent.sql", "w", encoding="utf-8") as f:
    f.write("\n".join(sql_lines))

print("jobportal_consistent.sql generated successfully!")
