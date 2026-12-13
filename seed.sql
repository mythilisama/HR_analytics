INSERT INTO departments (name, location) VALUES
    ('Engineering', 'Hyderabad'),
    ('Sales', 'Mumbai'),
    ('HR', 'Chennai'),
    ('Finance', 'Bengaluru'),
    ('Support', 'Pune');

INSERT INTO employees (name, email, role, salary, hire_date, department_id) VALUES
    ('Aarav Sharma',   'aarav@example.com',   'Senior Developer',  1450000, '2019-03-11', 1),
    ('Diya Reddy',     'diya@example.com',    'Developer',          920000, '2021-07-05', 1),
    ('Kabir Singh',    'kabir@example.com',   'Tech Lead',         1900000, '2017-01-23', 1),
    ('Meera Nair',     'meera@example.com',   'Junior Developer',   600000, '2023-06-19', 1),
    ('Rohan Mehta',    'rohan@example.com',   'Sales Manager',     1300000, '2018-09-02', 2),
    ('Ananya Iyer',    'ananya@example.com',  'Sales Executive',    550000, '2022-02-14', 2),
    ('Vikram Joshi',   'vikram@example.com',  'Sales Executive',    580000, '2021-11-30', 2),
    ('Sneha Kulkarni', 'sneha@example.com',   'HR Manager',        1100000, '2018-04-17', 3),
    ('Arjun Das',      'arjun@example.com',   'HR Executive',       500000, '2023-01-09', 3),
    ('Priya Menon',    'priya@example.com',   'Finance Manager',   1500000, '2016-08-22', 4),
    ('Karan Malhotra', 'karan@example.com',   'Accountant',         700000, '2020-05-25', 4),
    ('Isha Gupta',     'isha@example.com',    'Analyst',            820000, '2022-10-03', 4),
    ('Rahul Verma',    'rahul@example.com',   'Support Lead',       950000, '2019-12-12', 5),
    ('Neha Patel',     'neha@example.com',    'Support Agent',      420000, '2023-08-21', 5),
    ('Aditya Rao',     'aditya@example.com',  'Support Agent',      430000, '2022-03-07', 5),
    ('Lakshmi Pillai', 'lakshmi@example.com', 'Developer',         1000000, '2020-09-14', 1);