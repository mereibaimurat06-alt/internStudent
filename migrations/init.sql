CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student'
        CHECK (role IN ('student', 'employer', 'admin')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS internships (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    company VARCHAR(150) NOT NULL,
    city VARCHAR(100) NOT NULL,
    category VARCHAR(100) NOT NULL,
    work_format VARCHAR(100) NOT NULL,
    salary VARCHAR(100),
    description TEXT NOT NULL,
    requirements TEXT,
    employer_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS applications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    internship_id INTEGER NOT NULL REFERENCES internships(id),
    status VARCHAR(50) DEFAULT 'Қарастырылуда',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, internship_id)
);

CREATE TABLE IF NOT EXISTS project_profile (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    project_name VARCHAR(200) NOT NULL,
    slogan TEXT,
    problem_solution TEXT,
    target_audience TEXT,
    market_analysis TEXT,
    competitors TEXT,
    tam BIGINT DEFAULT 0,
    sam BIGINT DEFAULT 0,
    som BIGINT DEFAULT 0,
    market_source TEXT,
    mvp_conclusion TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS surveys (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150),
    university VARCHAR(200),
    specialty VARCHAR(150),
    experience VARCHAR(100),
    difficulty TEXT,
    suggestion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO project_profile (
    id,
    project_name,
    slogan,
    problem_solution,
    target_audience,
    market_analysis,
    competitors,
    mvp_conclusion
)
VALUES (
    1,
    'internStudent',
    'Мансабыңды бүгін баста!',
    'Студенттерге тағылымдама табуды жеңілдететін бірыңғай платформа.',
    '18-25 жас аралығындағы студенттер мен жас мамандар.',
    'Нарық көлемі сауалнама және ресми статистика арқылы анықталады.',
    'hh.kz, Enbek.kz, LinkedIn',
    'Build — MVP әзірлеп, студенттер арасында сынақтан өткізу.'
)
ON CONFLICT (id) DO NOTHING;

INSERT INTO internships (
    title, company, city, category,
    work_format, salary, description, requirements
)
VALUES
(
    'Python Developer Intern',
    'Demo IT Company',
    'Астана',
    'IT',
    'Гибрид',
    '150 000 ₸',
    'Python тілінде веб-қосымшаларды әзірлеу.',
    'Python, SQL, Git негіздерін білу'
),
(
    'Marketing Intern',
    'Demo Marketing',
    'Алматы',
    'Маркетинг',
    'Офлайн',
    '120 000 ₸',
    'Маркетингтік зерттеулер мен жарнама жасау.',
    'Коммуникация және аналитикалық дағдылар'
),
(
    'UI/UX Designer Intern',
    'Demo Design Studio',
    'Астана',
    'Дизайн',
    'Қашықтан',
    '100 000 ₸',
    'Веб-сайттар мен мобильді интерфейстерді жобалау.',
    'Figma бағдарламасын білу'
),
(
    'Data Analyst Intern',
    'Demo Analytics',
    'Алматы',
    'Аналитика',
    'Гибрид',
    '180 000 ₸',
    'Деректерді талдау және есептер дайындау.',
    'Excel, Python және SQL'
),
(
    'HR Intern',
    'Demo HR Company',
    'Астана',
    'HR',
    'Офлайн',
    '100 000 ₸',
    'Қызметкерлерді іріктеу процесіне қатысу.',
    'Ұйымдастырушылық қабілет'
);